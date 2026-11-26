# -*- coding: utf-8 -*-
"""Dieu An - trich lich su chat Claude Code thanh ban tom GON (it token).

Nguon DU PHONG: nguon chinh la hop-thu/ (cac doan chat tu ghi bai hoc).
Chi doc phan MOI cua moi file ~/.claude/projects/*/*.jsonl (nho vi tri trong trang-thai.json).
Mac dinh chi giu:
  - tin nguoi dung co dau hieu chinh sua/phan nan (★) + 1 cau Claude noi ngay truoc
  - loi cong cu, gop trung lap, dem so lan
Phien da ghi hop-thu van duoc doc (danh dau) vi hop thu hay ghi thieu. Ngay tinh theo gio may.
Che ma bi mat (token, key) truoc khi ghi.

Chay:  python -I trich-lich-su.py              (phan moi, ban gon)
       python -I trich-lich-su.py --day-du     (giu ca tin khong co ★)
       python -I trich-lich-su.py --tat-ca     (doc lai tu dau)
       python -I trich-lich-su.py --chi-xem    (chi ghi so lieu van hanh van-hanh/, khong dich vi tri)
In ra dong cuoi: KHONG_CO_GI_MOI neu khong co gi can doc.
"""
import json, os, re, sys, datetime, glob, collections

GOC = os.path.dirname(os.path.abspath(__file__))
PROJECTS = os.path.join(os.path.expanduser("~"), ".claude", "projects")
if os.name == "nt":  # duong dan dai tren Windows
    PROJECTS = "\\\\?\\" + os.path.abspath(PROJECTS)
TRANG_THAI = os.path.join(GOC, "trang-thai.json")
BAN_TOM = os.path.join(GOC, "ban-tom")
HOP_THU = os.path.join(GOC, "hop-thu")
VAN_HANH = os.path.join(GOC, "van-hanh")
GIOI_HAN_TIN = 600
GIOI_HAN_NGU_CANH = 160
GIOI_HAN_LOI = 140

RE_REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
RE_TAG_RAC = re.compile(r"<(command-[a-z-]+|local-command-[a-z-]+|ide_[a-z_]+)>.*?</\1>", re.S)
RE_SUA = re.compile(
    r"\b(sai|nhầm|lỗi|không phải|không đúng|chưa đúng|chưa được|chưa thấy|vẫn|lại đi|làm lại|sửa|đừng|"
    r"không được|tại sao|sao lại|thiếu|bị|hỏng|không chạy|không hoạt động|quên|phải là|ý tôi|"
    r"tôi đã nói|đã bảo|lần sau|từ nay|luôn luôn|không cần|bỏ|xấu|chậm|lâu quá|kém|tệ)\b", re.I)
RE_BI_MAT = re.compile(
    r"(Bearer\s+[A-Za-z0-9._\-]{12,}|sk-[A-Za-z0-9_\-]{12,}|AIza[0-9A-Za-z_\-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}"
    r"|eyJ[A-Za-z0-9_\-]{20,}\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+|\b[0-9a-f]{40,}\b|\b\d{8,10}:[A-Za-z0-9_\-]{30,})")
LOAI_BO_DAU = ("<scheduled-task", "[Request interrupted", "This session is being continued",
               "<task-notification", "<side-sessions-event", "<ci-monitor-event", "Caveat:")
RE_SO = re.compile(r"\d+")


def ngay_dia_phuong(ts):
    """Lich su luu gio UTC; doi sang ngay theo gio may (VN = UTC+7) de khong lech ngay."""
    try:
        return datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone().date().isoformat()
    except Exception:
        return ts[:10]


def lam_sach(t):
    t = RE_BI_MAT.sub("[ĐÃ CHE]", t)
    t = RE_REMINDER.sub("", t)
    t = RE_TAG_RAC.sub("", t)
    return re.sub(r"\s+", " ", t).strip()


def cat(t, n):
    return t if len(t) <= n else t[:n] + "…"


def doc_trang_thai():
    try:
        with open(TRANG_THAI, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"files": {}}


def phien_da_ghi_hop_thu():
    ids = set()
    for p in glob.glob(os.path.join(HOP_THU, "**", "*.md"), recursive=True):
        ten = os.path.basename(p)
        m = re.search(r"([0-9a-f]{8})", ten)
        if m:
            ids.add(m.group(1))
    return ids


def xu_ly_file(path, bat_dau):
    tin, loi = [], []
    ngu_canh, so_dong = "", 0
    tk = {"vao": 0, "cache": 0, "ra": 0, "luot": 0, "cong_cu": 0, "chup": 0, "agent": 0, "tin": 0, "dau": "", "_ids": set()}
    with open(path, encoding="utf-8", errors="replace") as f:
        for so_dong, dong in enumerate(f, 1):
            if so_dong <= bat_dau:
                continue
            try:
                r = json.loads(dong)
            except Exception:
                continue
            if r.get("isSidechain") or r.get("isMeta"):
                continue
            msg = r.get("message") or {}
            nd = msg.get("content")
            gio = ngay_dia_phuong(r.get("timestamp") or "")
            if r.get("type") == "assistant":  # so lieu van hanh (0 token)
                u, mid = msg.get("usage") or {}, msg.get("id")
                if u and mid not in tk["_ids"]:
                    tk["_ids"].add(mid)
                    mh = str(msg.get("model") or "")
                    for ten in ("opus", "sonnet", "haiku", "fable"):
                        if ten in mh:
                            tk.setdefault("mo_hinh", set()).add(ten)
                    tk["vao"] += (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0)
                    tk["cache"] += u.get("cache_read_input_tokens") or 0
                    tk["ra"] += u.get("output_tokens") or 0
                    tk["luot"] += 1
                for b in nd if isinstance(nd, list) else []:
                    if isinstance(b, dict) and b.get("type") == "tool_use":
                        ten = b.get("name", "")
                        inp = b.get("input") or {}
                        tk["cong_cu"] += 1
                        if ten in ("Agent", "Task"):
                            tk["agent"] += 1
                        if "screenshot" in ten or inp.get("action") in ("screenshot", "zoom"):
                            tk["chup"] += 1
            if r.get("type") == "assistant" and isinstance(nd, list):
                chu = " ".join(b.get("text", "") for b in nd if b.get("type") == "text").strip()
                if chu:
                    ngu_canh = lam_sach(chu)
            elif r.get("type") == "user":
                khoi = [{"type": "text", "text": nd}] if isinstance(nd, str) else (nd or [])
                for b in khoi:
                    if not isinstance(b, dict):
                        continue
                    if b.get("type") == "text":
                        t = lam_sach(b.get("text", ""))
                        if t and not t.startswith(LOAI_BO_DAU):
                            tin.append((gio, cat(t, GIOI_HAN_TIN), cat(ngu_canh, GIOI_HAN_NGU_CANH)))
                            tk["tin"] += 1
                            if not tk["dau"] and bat_dau == 0:
                                tk["dau"] = cat(t, 220)
                    elif b.get("type") == "tool_result" and b.get("is_error"):
                        c = b.get("content")
                        if isinstance(c, list):
                            c = " ".join(x.get("text", "") for x in c if isinstance(x, dict))
                        c = lam_sach(str(c or ""))
                        if c and "doesn't want to proceed" not in c and "rejected" not in c[:80]:
                            loi.append(cat(c, GIOI_HAN_LOI))
    tk.pop("_ids")
    return so_dong, tin, loi, tk


def ghi_van_hanh(ds, hom_nay):
    """So lieu van hanh cho Kaizen: token that, luot cong cu, chup man hinh, agent con, cau giao viec dau."""
    if not ds:
        return None
    os.makedirs(VAN_HANH, exist_ok=True)
    tong = collections.Counter()
    for _, _, t in ds:
        for k in ("vao", "cache", "ra", "luot", "cong_cu", "chup", "agent", "tin"):
            tong[k] += t[k]
    k = lambda n: f"{n/1000:.0f}k"
    ra = [f"# Số liệu vận hành {hom_nay} (phần mới kể từ lần chạy trước)\n",
          f"Tổng: {len(ds)} phiên · {tong['tin']} tin người dùng · {tong['luot']} lượt Claude · {tong['cong_cu']} lần gọi công cụ"
          f" · {tong['chup']} ảnh chụp màn hình · {tong['agent']} agent con\n",
          f"Token: vào mới {k(tong['vao'])} · đọc lại cache {k(tong['cache'])} · ra {k(tong['ra'])}\n",
          "\n## Phiên tốn nhất (token vào mới + ra)\n",
          "| dự án · phiên | mô hình | tin | lượt | công cụ | chụp | agent | vào mới | cache | ra |\n|---|---|---|---|---|---|---|---|---|---|\n"]
    for du_an, sid, t in sorted(ds, key=lambda x: -(x[2]["vao"] + x[2]["ra"]))[:15]:
        mh = "+".join(sorted(t.get("mo_hinh") or [])) or "?"
        ra.append(f"| {du_an} · {sid} | {mh} | {t['tin']} | {t['luot']} | {t['cong_cu']} | {t['chup']} | {t['agent']}"
                  f" | {k(t['vao'])} | {k(t['cache'])} | {k(t['ra'])} |\n")
    dau = [(du_an, sid, t["dau"]) for du_an, sid, t in ds if t["dau"]]
    if dau:
        ra.append("\n## Câu giao việc đầu tiên của các phiên mới (xem cách giao việc)\n")
        ra += [f"- {du_an} · {sid}: {d}\n" for du_an, sid, d in dau[:25]]
    out = os.path.join(VAN_HANH, f"{hom_nay}_{datetime.datetime.now():%H%M}.md")
    with open(out, "w", encoding="utf-8") as f:
        f.writelines(ra)
    return out


def main():
    day_du = "--day-du" in sys.argv
    tt = {"files": {}} if "--tat-ca" in sys.argv else doc_trang_thai()
    os.makedirs(BAN_TOM, exist_ok=True)
    bo_qua = phien_da_ghi_hop_thu()
    hom_nay = datetime.date.today().isoformat()
    ra, dem_loi = [], collections.Counter()
    mau_loi = {}
    so_tin = so_phien = 0
    van_hanh = []
    for path in sorted(glob.glob(os.path.join(PROJECTS, "*", "*.jsonl")), key=os.path.getmtime):
        khoa = os.path.relpath(path, PROJECTS)
        cu = tt["files"].get(khoa, {})
        mtime = os.path.getmtime(path)
        if cu.get("mtime") == mtime:
            continue
        so_dong, tin, loi, tk = xu_ly_file(path, cu.get("dong", 0))
        tt["files"][khoa] = {"dong": so_dong, "mtime": mtime}
        sid = os.path.basename(path)[:8]
        if tk["luot"] or tk["tin"]:
            van_hanh.append((khoa.split(os.sep)[0][-24:], sid, tk))
        for l in loi:  # gop loi giong nhau (bo so) de dem
            k = RE_SO.sub("#", l[:70])
            dem_loi[k] += 1
            mau_loi.setdefault(k, l)
        # Khong bo qua phien da ghi hop thu: hop thu thuong chi ghi 1-3 y, de sot.
        chon = [t for t in tin if day_du or RE_SUA.search(t[1])]
        if not chon:
            continue
        so_phien += 1
        du_an = khoa.split(os.sep)[0][-30:]
        ghi_chu = " (phiên này đã ghi hộp thư: chỉ lấy ý hộp thư chưa có)" if sid in bo_qua else ""
        ra.append(f"\n## {du_an} · {sid}{ghi_chu}\n")
        for gio, t, nc in chon:
            so_tin += 1
            if nc:
                ra.append(f"  ↳ C: {nc}\n")
            ra.append(f"- [{gio}] ★ {t}\n")
    loi_lap = [(n, mau_loi[k]) for k, n in dem_loi.most_common(25) if n >= 2]
    if loi_lap:
        ra.append("\n## Lỗi công cụ lặp lại (số lần · mẫu)\n")
        ra += [f"- {n}× {m}\n" for n, m in loi_lap]
    vh = ghi_van_hanh(van_hanh, hom_nay)
    if vh:
        print("VAN_HANH", vh)
    if "--chi-xem" in sys.argv:  # chi lay so lieu van hanh cho Kaizen, khong dich vi tri doc
        return
    tt["lan_chay_cuoi"] = datetime.datetime.now().isoformat(timespec="seconds")
    with open(TRANG_THAI, "w", encoding="utf-8") as f:
        json.dump(tt, f, ensure_ascii=False)
    if not ra:
        print("KHONG_CO_GI_MOI")
        return
    dau = [f"# Bản tóm {hom_nay} — {so_phien} phiên, {so_tin} tin ★, {len(loi_lap)} loại lỗi lặp\n",
           "↳ C = Claude nói ngay trước; ★ = người dùng chỉnh/phàn nàn\n"]
    out = os.path.join(BAN_TOM, f"{hom_nay}_{datetime.datetime.now():%H%M}.md")
    with open(out, "w", encoding="utf-8") as f:
        f.writelines(dau + ra)
    print(out)
    print(f"phien={so_phien} tin={so_tin} loi_lap={len(loi_lap)} KB={os.path.getsize(out)//1024}")


if __name__ == "__main__":
    main()
