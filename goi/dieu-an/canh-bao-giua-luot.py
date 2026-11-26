# Cảnh báo GIỮA LƯỢT (hook PostToolUse): khi Claude tự làm nhiều bước trong 1 lượt và tổng token
# (kể cả phần đọc lại cache) vượt mỗi mốc 1.000.000, nhắc Claude dừng lại, chia nhỏ việc hoặc đổi cách rẻ hơn.
# Đọc nối tiếp từ vị trí lần trước (lưu ở canh-bao/<phiên>.json) nên mỗi lần chạy rất nhanh.
import json, sys, os

MOC = 1_000_000
THU_MUC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "canh-bao")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    for luong in (sys.stdout, sys.stderr):
        try:
            luong.reconfigure(encoding="utf-8")
        except Exception:
            pass
    try:
        vao = json.loads(sys.stdin.read() or "{}")
    except Exception:
        return
    duong, phien = vao.get("transcript_path") or "", vao.get("session_id") or "x"
    if os.name == "nt" and duong and not duong.startswith("\\\\?\\"):
        duong = "\\\\?\\" + os.path.abspath(duong)
    if not duong or not os.path.exists(duong):
        return
    import importlib.util
    sp = importlib.util.spec_from_file_location("cbp", os.path.join(os.path.dirname(os.path.abspath(__file__)), "canh-bao-phien.py"))
    cbp = importlib.util.module_from_spec(sp); sp.loader.exec_module(cbp)
    os.makedirs(THU_MUC, exist_ok=True)
    tt_file = os.path.join(THU_MUC, f"{phien}.json")
    try:
        tt = json.load(open(tt_file, encoding="utf-8"))
    except Exception:
        tt = {"pos": 0, "tong": 0, "da_bao": 0, "ids": []}
    ids = set(tt.get("ids", []))
    with open(duong, "rb") as f:
        f.seek(tt["pos"])
        for dong in f:
            if not dong.endswith(b"\n"):
                break  # dòng đang ghi dở, lần sau đọc
            tt["pos"] += len(dong)
            try:
                r = json.loads(dong)
            except Exception:
                continue
            if cbp.la_luot_that(r):
                tt["tong"], tt["da_bao"], ids = 0, 0, set()
                continue
            if r.get("type") == "assistant" and not r.get("isSidechain"):
                m = r.get("message") or {}
                if m.get("id") in ids:
                    continue
                ids.add(m.get("id"))
                u = m.get("usage") or {}
                tt["tong"] += sum((u.get(k) or 0) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"))
            kq = r.get("toolUseResult")
            if isinstance(kq, dict):
                tt["tong"] += kq.get("totalTokens") or 0  # agent con
    tt["ids"] = list(ids)[-200:]
    muc = tt["tong"] // MOC
    loi = None
    if muc > tt["da_bao"]:
        tt["da_bao"] = muc
        loi = (f"[Cảnh báo 1 triệu token] Lượt này Claude đã tự làm tới khoảng {tt['tong']:,} token (tính cả phần đọc lại). "
               "Theo luật người dùng: DỪNG làm tiếp theo cách cũ. Xem lại: việc có nên chia nhỏ (giao agent con model rẻ, "
               "mở phiên mới có file bàn giao), có bước nào lặp/đọc thừa, model đang dùng có đúng tầm việc không. "
               "Chọn cách rẻ hơn rồi mới làm tiếp, và báo người dùng ngắn gọn: đã tốn bao nhiêu, đổi cách gì. "
               "Ghi 1 dòng 'tự học' vào hộp thư Diệu An.")
    json.dump(tt, open(tt_file, "w", encoding="utf-8"))
    if loi:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": loi}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
