# -*- coding: utf-8 -*-
"""Doc luot lich su chat kieu nguoi lam: nhin metadata truoc, chi danh dau phien dang doc ky.

Dung:  python luot-phien.py --days 7 [--max 80] [--min-turns 30] [--all]
Moi phien 1 dong:  [*]#du-an | ten | ngay tao | so luot | hoi dau | bao cao cuoi
  * = dang doc ky (nhieu luot / bao cao co chu loi-cho-chua / bi cat ngang)
Phien con (spawnedFrom): khong doc lich su, chi ghi "con cua <phien me>".
Chi mo transcript day du cua phien co dau *. Transcript: ~/.claude/projects/*/<cliSessionId>.jsonl
"""
import argparse, glob, json, os, re, sys, time

HOME = os.path.expanduser("~")
SESS = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Claude-Data", "*", "claude-code-sessions")
MA_DU_AN = os.path.join(HOME, ".claude", "dieu-an", "ma-du-an.json")
PROJECTS = os.path.join(HOME, ".claude", "projects")
FLAG_WORDS = re.compile(r"lỗi|chờ|chưa|error|fail|blocked", re.I)
REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)


def short(s, n=150):
    s = re.sub(r"\s+", " ", s or "").strip()
    return s[:n] + ("…" if len(s) > n else "")


def project_no(cwd, ma):
    if not cwd:
        return "?"
    c = cwd.rstrip("\\/").lower()
    best = None
    for path, no in ma.items():
        p = path.rstrip("\\/").lower()
        if c == p or c.startswith(p + "\\"):
            if best is None or len(p) > best[0]:
                best = (len(p), no)
    return str(best[1]) if best else "-"


def first_question(path, spawned):
    """Doc tu dau file, dung ngay o tin nhan user dau tien co chu (khong doc ca file)."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for i, line in enumerate(f):
                if i > 200:
                    break
                if '"type":"user"' not in line:
                    continue
                msg = json.loads(line).get("message", {})
                c = msg.get("content")
                if isinstance(c, list):
                    c = " ".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
                c = REMINDER.sub("", c or "").strip()
                if not c:
                    continue
                if spawned and "\nTask:" in c:
                    c = c.split("\nTask:", 1)[1]
                return re.sub(r"^Background \(from the session that started this one\):\s*", "", c)
    except OSError:
        pass
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=float, default=7)
    ap.add_argument("--max", type=int, default=80, help="so dong toi da in ra")
    ap.add_argument("--min-turns", type=int, default=30, help="tu bao nhieu luot thi danh dau doc ky")
    ap.add_argument("--all", action="store_true", help="tinh ca phien da luu tru")
    ap.add_argument("--only-flagged", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    try:
        ma = json.load(open(MA_DU_AN, encoding="utf-8"))
    except Exception:
        ma = {}
    cutoff = (time.time() - a.days * 86400) * 1000

    # chi muc transcript theo ten file (1 lan quet thu muc, khong doc noi dung)
    tx = {}
    for d in os.scandir(PROJECTS):
        if d.is_dir():
            for e in os.scandir(d.path):
                if e.name.endswith(".jsonl"):
                    tx[e.name[:-6]] = e.path

    rows, titles = [], {}
    for fp in glob.glob(os.path.join(SESS, "*", "*", "local_*.json")):
        try:
            d = json.load(open(fp, encoding="utf-8"))
        except Exception:
            continue
        titles[d.get("sessionId")] = d.get("title") or ""
        if (d.get("lastActivityAt") or d.get("createdAt") or 0) < cutoff:
            continue
        if d.get("isArchived") and not a.all:
            continue
        rows.append(d)

    out = []
    for d in sorted(rows, key=lambda x: x.get("lastActivityAt") or 0, reverse=True):
        sp = d.get("spawnedFrom") if not d.get("lineageDetached") else None
        turns = d.get("completedTurns") or 0
        rep = d.get("lastTurnReport") or ""
        if isinstance(rep, dict):
            rep = rep.get("text") or json.dumps(rep, ensure_ascii=False)
        why = []
        if turns >= a.min_turns:
            why.append(f"{turns} lượt")
        if FLAG_WORDS.search(rep):
            why.append("báo cáo có lỗi/chờ/chưa")
        if d.get("lastTurnCutShort"):
            why.append("bị cắt ngang")
        if a.only_flagged and not why:
            continue
        q = first_question(tx.get(d.get("cliSessionId"), ""), bool(sp))
        day = time.strftime("%d/%m %H:%M", time.localtime((d.get("createdAt") or 0) / 1000))
        mark = "*" if why else " "
        line = f"{mark}#{project_no(d.get('cwd'), ma)} | {short(d.get('title'), 60)} | {day} | {turns} lượt"
        if sp:
            parent = titles.get(sp.get("sessionId")) or sp.get("name") or sp.get("sessionId", "")
            line += f" | con của: {short(parent, 50)}"
        line += f" | hỏi: {short(q)} | cuối: {short(rep)}"
        if why:
            line += f" | ĐỌC KỸ ({', '.join(why)}) id={d.get('sessionId')}"
        out.append(line)

    flagged = sum(1 for l in out if l.startswith("*"))
    for l in out[: a.max]:
        print(l)
    if len(out) > a.max:
        print(f"... còn {len(out) - a.max} phiên nữa (tăng --max hoặc dùng --only-flagged)")
    print(f"== {len(out)} phiên trong {a.days:g} ngày, {flagged} phiên đáng đọc kỹ, chạy {time.time() - t0:.2f}s")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
