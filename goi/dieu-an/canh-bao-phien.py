# Cảnh báo phiên dài và thao tác tốn token (hook UserPromptSubmit, không tốn token khi im lặng).
# Đọc transcript của đoạn chat hiện tại, in nhắc nhở vào ngữ cảnh khi:
#  - số lượt người dùng (từ lần nén gần nhất) đạt 30, rồi mỗi 10 lượt sau đó;
#  - lượt trả lời trước tốn > 100.000 token mới (không tính phần đọc lại cache), hoặc một agent con tốn > 100.000.
import json, sys, os

NGUONG_LUOT = 30
NGUONG_TOKEN = 100_000
BO_QUA = ("This session is being continued", "<scheduled-task", "[Request interrupted", "<task-notification", "<side-sessions-event",
          "<ci-monitor-event", "Caveat:", "<command-", "<local-command")


def la_luot_that(r):
    tk = r.get("attachment")
    if isinstance(tk, dict) and tk.get("type") == "queued_command" and not r.get("isSidechain"):
        return bool(str(tk.get("prompt") or "").strip())  # tin người dùng gửi chen khi Claude đang làm
    if r.get("type") != "user" or r.get("isMeta") or r.get("isSidechain"):
        return False
    c = (r.get("message") or {}).get("content")
    if isinstance(c, list):
        if any(isinstance(x, dict) and x.get("type") == "tool_result" for x in c):
            return False
        c = " ".join(x.get("text", "") for x in c if isinstance(x, dict))
    if not isinstance(c, str) or not c.strip():
        return False
    return not c.lstrip().startswith(BO_QUA)


def main():
    for luong in (sys.stdout, sys.stderr):
        try:
            luong.reconfigure(encoding="utf-8")  # python -I bỏ qua PYTHONIOENCODING, tiếng Việt sẽ lỗi nếu không đặt
        except Exception:
            pass
    try:
        vao = json.loads(sys.stdin.read() or "{}")
    except Exception:
        return
    duong = vao.get("transcript_path") or ""
    if os.name == "nt" and duong and not duong.startswith("\\\\?\\"):
        duong = "\\\\?\\" + os.path.abspath(duong)
    if not duong or not os.path.exists(duong):
        return
    luot, token_luot, agent_lon, ids = 0, 0, [], set()
    with open(duong, encoding="utf-8", errors="ignore") as f:
        for dong in f:
            try:
                r = json.loads(dong)
            except Exception:
                continue
            noi_dung = (r.get("message") or {}).get("content")
            if r.get("isCompactSummary") or (isinstance(noi_dung, str) and noi_dung.startswith("This session is being continued")):
                continue  # lần nén không tính là lượt; số lượt vẫn cộng dồn cả phiên
            if la_luot_that(r):
                luot += 1
                token_luot, agent_lon = 0, []  # chỉ giữ số của lượt gần nhất
                continue
            if r.get("type") == "assistant" and not r.get("isSidechain"):
                m = r.get("message") or {}
                mid = m.get("id")
                if mid in ids:
                    continue
                ids.add(mid)
                u = m.get("usage") or {}
                token_luot += (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0) + (u.get("output_tokens") or 0)
            kq = r.get("toolUseResult")
            if isinstance(kq, dict) and (kq.get("totalTokens") or 0) > NGUONG_TOKEN:
                agent_lon.append(kq.get("totalTokens"))
    luot += 1  # tính cả lượt đang gửi
    if os.environ.get("CANH_BAO_XEM"):
        print(f"(xem thử) luot={luot} token_luot={token_luot} agent_lon={agent_lon}", file=sys.stderr)
    loi = []
    if luot >= NGUONG_LUOT and (luot - NGUONG_LUOT) % 10 == 0:
        loi.append(f"[Cảnh báo phiên dài] Đây là lượt thứ {luot} của đoạn chat. Theo luật người dùng: quá {NGUONG_LUOT} lượt thì "
                   "làm xong ý đang dở, viết file bàn giao ngắn (việc đã xong, việc còn lại, file liên quan) rồi đề nghị mở phiên mới; "
                   "nói thẳng với người dùng việc này đang rối ở đâu (giao việc chưa rõ, việc quá to, hay đổi hướng nhiều lần).")
    if token_luot > NGUONG_TOKEN:
        loi.append(f"[Cảnh báo token] Lượt trả lời trước tốn khoảng {token_luot:,} token mới (chưa tính phần đọc lại). "
                   "Báo người dùng ngay ở đầu câu trả lời: tốn bao nhiêu, vì sao, lần sau làm cách nào rẻ hơn.")
    for t in agent_lon:
        loi.append(f"[Cảnh báo token] Một agent con ở lượt trước tốn {t:,} token. Báo người dùng ngay: agent nào, vì sao, cách rẻ hơn.")
    if loi:
        print("\n".join(loi))


if __name__ == "__main__":
    main()
