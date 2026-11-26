# -*- coding: utf-8 -*-
"""Cài hoặc cập nhật Diệu An vào ~/.claude. Chạy lại bao nhiêu lần cũng được.

  python -I cai-dat.py --repo <link>        cài / cập nhật (giữ nguyên bài học riêng)
  python -I cai-dat.py --bai-hoc-moi        chỉ xem bài học chung mới trong repo mà máy chưa có
  python -I cai-dat.py --bai-hoc-moi --them thêm các bài học đó vào cuối bài học chung
  python -I cai-dat.py --kiem-tra           chỉ chạy thử các hook
  --home <thư mục>                           cài vào thư mục khác (để thử), mặc định là thư mục người dùng

Không bao giờ ghi đè: bai-hoc-chung.md, chi-tiet/, hop-thu/*.md, lich-su/, nhat-ky.md, kiem-chung.md, kaizen/.
settings.json được GỘP (thêm hook còn thiếu, không xoá gì), có sao lưu trước khi ghi.
"""
import argparse, datetime, json, os, re, shutil, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8")
DAY = os.path.dirname(os.path.abspath(__file__))
GOI = os.path.join(DAY, "goi")
MAU = os.path.join(DAY, "mau")
MOC_CLAUDE_MD = "## Bài học chung (do agent Diệu An"
HOOKS = [  # (sự kiện, matcher, script)
    ("UserPromptSubmit", None, "canh-bao-phien.py"),
    ("PostToolUse", None, "canh-bao-giua-luot.py"),
    ("PreToolUse", "Bash", "cat-ket-qua-dai.py"),
]
THU_MUC_TRONG = ["ban-tom", "chi-tiet", "lich-su", "hop-thu/da-xu-ly", "canh-bao", "van-hanh", "kaizen", "soat", "sao-luu"]


def doc(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def ghi(p, nd):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(nd)


def lenh_python():
    ten = "python" if os.name == "nt" else "python3"
    if shutil.which(ten):
        return ten
    return '"' + sys.executable.replace("\\", "/") + '"'


def chep_goi(C):
    """Chép script/agent (ghi đè, sao lưu bản cũ khác nội dung)."""
    da_chep = 0
    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    for goc, _, files in os.walk(GOI):
        for ten in files:
            nguon = os.path.join(goc, ten)
            tuong_doi = os.path.relpath(nguon, GOI)
            dich = os.path.join(C, tuong_doi)
            if os.path.exists(dich):
                if doc(dich) == doc(nguon):
                    continue
                sl = os.path.join(C, "dieu-an", "sao-luu", ts, tuong_doi)
                os.makedirs(os.path.dirname(sl), exist_ok=True)
                shutil.copy2(dich, sl)
            ghi(dich, doc(nguon))
            da_chep += 1
    return da_chep


def bai_hoc_cong_dong():
    """Trả về (thân bài, danh sách dòng luật) của bai-hoc-cong-dong.md, bỏ phần chú thích đầu file."""
    nd = doc(os.path.join(DAY, "bai-hoc-cong-dong.md"))
    than = nd[nd.index("\n## ") + 1:] if "\n## " in nd else nd
    return than, [d for d in than.splitlines() if d.startswith("- ")]


def khoa(dong):
    t = re.sub(r"\[×.*?\]\s*$", "", dong)
    t = re.sub(r"\(vì.*?\)", "", t)
    t = re.sub(r"[^\w]+", " ", t.lower().replace("⚠️", "")).strip()
    return t[:60]


def tao_file_rieng_neu_chua_co(C):
    G = os.path.join(C, "dieu-an")
    moi = []
    bh = os.path.join(G, "bai-hoc-chung.md")
    if not os.path.exists(bh):
        than, _ = bai_hoc_cong_dong()
        ghi(bh, doc(os.path.join(MAU, "dau-bai-hoc-chung.md")) + "\n" + than.rstrip() + "\n\n## Mục lục chi tiết\n(chưa có — Diệu An sẽ thêm khi có bài học theo chủ đề)\n")
        moi.append("bai-hoc-chung.md")
    for ten, dich in (("kiem-chung.md", "kiem-chung.md"), ("so-kaizen.md", "kaizen/so-kaizen.md")):
        p = os.path.join(G, dich)
        if not os.path.exists(p):
            ghi(p, doc(os.path.join(MAU, ten)))
            moi.append(dich)
    for d in THU_MUC_TRONG:
        os.makedirs(os.path.join(G, d), exist_ok=True)
    return moi


def gop_settings(C, py):
    p = os.path.join(C, "settings.json")
    if os.path.exists(p):
        tho = doc(p)
        try:
            s = json.loads(tho) if tho.strip() else {}
        except Exception as e:
            sys.exit(f"LOI: settings.json không đọc được ({e}). Không sửa gì. Hãy sửa file đó rồi chạy lại.")
        ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        ghi(os.path.join(C, "dieu-an", "sao-luu", f"settings-{ts}.json"), tho)
    else:
        s = {}
    G = os.path.join(C, "dieu-an").replace("\\", "/")
    hooks = s.setdefault("hooks", {})
    bao = []
    for su_kien, matcher, script in HOOKS:
        lenh = f'{py} -I "{G}/{script}"'
        ds = hooks.setdefault(su_kien, [])
        co = False
        for nhom in ds:
            for h in nhom.get("hooks", []):
                if script in str(h.get("command", "")):
                    co = True
                    if h["command"] != lenh:
                        h["command"] = lenh
                        bao.append(f"cập nhật hook {su_kien}")
        if not co:
            muc = {"hooks": [{"type": "command", "command": lenh, "timeout": 10}]}
            if matcher:
                muc = {"matcher": matcher, **muc}
            ds.append(muc)
            bao.append(f"thêm hook {su_kien}")
    lenh_tt = f'{py} -I "{G}/thanh-trang-thai.py"'
    tt = s.get("statusLine")
    if not tt:
        s["statusLine"] = {"type": "command", "command": lenh_tt}
        bao.append("thêm thanh trạng thái")
    elif "thanh-trang-thai.py" in str(tt.get("command", "")):
        if tt.get("command") != lenh_tt:
            tt["command"] = lenh_tt
            bao.append("cập nhật thanh trạng thái")
    else:
        bao.append("GIỮ thanh trạng thái sẵn có của bạn (không thay)")
    ghi(p, json.dumps(s, ensure_ascii=False, indent=2) + "\n")
    return bao


def gop_claude_md(C):
    p = os.path.join(C, "CLAUDE.md")
    cu = doc(p) if os.path.exists(p) else ""
    if MOC_CLAUDE_MD in cu:
        return False
    doan = doc(os.path.join(MAU, "doan-claude-md.md"))
    ghi(p, (cu.rstrip() + "\n\n" if cu.strip() else "") + doan)
    return True


def chay(lenh, du_lieu):
    r = subprocess.run(lenh, shell=True, input=json.dumps(du_lieu, ensure_ascii=False).encode("utf-8"),
                       capture_output=True, timeout=30)
    return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")


def kiem_tra(C):
    """Chạy đúng các lệnh hook đã ghi trong settings.json với dữ liệu giả."""
    s = json.loads(doc(os.path.join(C, "settings.json")))
    lenh = {}
    for su_kien, _, script in HOOKS:
        for nhom in s["hooks"].get(su_kien, []):
            for h in nhom.get("hooks", []):
                if script in h.get("command", ""):
                    lenh[script] = h["command"]
    tam = os.path.join(C, "dieu-an", "canh-bao", "_kiem-tra")
    os.makedirs(tam, exist_ok=True)
    tx = os.path.join(tam, "tx.jsonl")
    with open(tx, "w", encoding="utf-8") as f:
        for i in range(29):
            f.write(json.dumps({"type": "user", "message": {"role": "user", "content": f"câu hỏi {i}"}}, ensure_ascii=False) + "\n")
            f.write(json.dumps({"type": "assistant", "message": {"id": f"m{i}", "usage": {
                "input_tokens": 10, "cache_read_input_tokens": 60000 if i < 28 else 1000000, "output_tokens": 5000 if i < 28 else 120000}}}) + "\n")
    ket_qua, ok = [], True

    def ghi_kq(ten, dat, ghi_chu=""):
        nonlocal ok
        ok = ok and dat
        ket_qua.append(f"  {'OK ' if dat else 'LỖI'} {ten}{(' — ' + ghi_chu) if ghi_chu else ''}")

    ec, out, err = chay(lenh.get("canh-bao-phien.py", "false"), {"transcript_path": tx, "session_id": "kiem-tra"})
    ghi_kq("cảnh báo 30 lượt", ec == 0 and "lượt thứ 30" in out, err.strip()[-200:])
    ghi_kq("cảnh báo 100k token", "[Cảnh báo token]" in out)
    ec, out, err = chay(lenh.get("canh-bao-giua-luot.py", "false"), {"transcript_path": tx, "session_id": "_kiem-tra-cai-dat"})
    ghi_kq("cảnh báo 1 triệu token giữa lượt", ec == 0 and "1 triệu token" in out, err.strip()[-200:])
    ec, out, err = chay(lenh.get("cat-ket-qua-dai.py", "false"), {"tool_name": "Bash", "tool_input": {"command": "pip install abc"}})
    ghi_kq("cắt kết quả lệnh dài", ec == 0 and "updatedInput" in out, err.strip()[-200:])
    ec, out, err = chay(lenh.get("cat-ket-qua-dai.py", "false"), {"tool_name": "Bash", "tool_input": {"command": "ls"}})
    ghi_kq("lệnh ngắn để nguyên", ec == 0 and out.strip() == "")
    tt = s.get("statusLine", {}).get("command", "")
    if "thanh-trang-thai.py" in tt:
        ec, out, err = chay(tt, {"model": {"display_name": "Sonnet"}, "context_window": {"used_percentage": 55}})
        ghi_kq("thanh trạng thái", ec == 0 and "55%" in out, err.strip()[-200:])
    shutil.rmtree(tam, ignore_errors=True)
    try:
        os.remove(os.path.join(C, "dieu-an", "canh-bao", "_kiem-tra-cai-dat.json"))
    except OSError:
        pass
    print("\n".join(ket_qua))
    print("KIEM_TRA", "OK" if ok else "LOI")
    return ok


def bai_hoc_moi(C, them):
    p = os.path.join(C, "dieu-an", "bai-hoc-chung.md")
    cu = doc(p) if os.path.exists(p) else ""
    co = {khoa(d) for d in cu.splitlines() if d.startswith("- ")}
    _, ds = bai_hoc_cong_dong()
    moi = [d for d in ds if khoa(d) not in co]
    if not moi:
        print("BAI_HOC_MOI 0 (máy đã có đủ bài học chung của repo)")
        return
    if not them:
        print(f"BAI_HOC_MOI {len(moi)}")
        print("\n".join(moi))
        return
    muc = "## Nhận từ repo Diệu An"
    if muc in cu:
        nd = cu.replace(muc + "\n", muc + "\n" + "\n".join(moi) + "\n", 1)
    elif "## Mục lục chi tiết" in cu:
        nd = cu.replace("## Mục lục chi tiết", muc + "\n" + "\n".join(moi) + "\n\n## Mục lục chi tiết", 1)
    else:
        nd = cu.rstrip() + "\n\n" + muc + "\n" + "\n".join(moi) + "\n"
    ghi(p, nd)
    print(f"DA_THEM {len(moi)} bài học vào {p}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--home", default=os.path.expanduser("~"))
    ap.add_argument("--repo", default="")
    ap.add_argument("--bai-hoc-moi", action="store_true")
    ap.add_argument("--them", action="store_true")
    ap.add_argument("--kiem-tra", action="store_true")
    a = ap.parse_args()
    C = os.path.join(os.path.abspath(a.home), ".claude")
    if a.bai_hoc_moi:
        return bai_hoc_moi(C, a.them)
    if a.kiem_tra:
        sys.exit(0 if kiem_tra(C) else 1)
    lan_dau = not os.path.exists(os.path.join(C, "dieu-an", "bai-hoc-chung.md"))
    os.makedirs(C, exist_ok=True)
    n = chep_goi(C)
    moi = tao_file_rieng_neu_chua_co(C)
    if lan_dau:
        ghi(os.path.join(C, "dieu-an", "kaizen", "BAT"), "Có file này thì Diệu An đưa 2 ý Kaizen mỗi ngày. Xoá file để tắt.\n")
    pb = doc(os.path.join(DAY, "PHIEN-BAN.txt")).strip()
    ghi(os.path.join(C, "dieu-an", "phien-ban-goi.txt"), pb + "\n")
    if a.repo:
        ghi(os.path.join(C, "dieu-an", "nguon-repo.txt"), a.repo.strip() + "\n")
    bao = gop_settings(C, lenh_python())
    them_md = gop_claude_md(C)
    print(f"{'CAI_MOI' if lan_dau else 'CAP_NHAT'} phiên bản {pb} vào {C}")
    print(f"  chép {n} file chương trình; tạo mới: {', '.join(moi) or 'không (giữ bài học riêng)'}")
    print(f"  settings.json: {', '.join(bao) or 'đã đủ, không đổi'}")
    print(f"  CLAUDE.md: {'đã thêm dòng nạp bài học' if them_md else 'đã có, không đổi'}")
    sys.exit(0 if kiem_tra(C) else 1)


if __name__ == "__main__":
    main()
