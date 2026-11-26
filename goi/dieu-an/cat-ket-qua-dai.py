# Móc PreToolUse (Bash): lệnh hay ra kết quả dài (test, build, cài gói, ffmpeg) thì
# lưu bản đầy đủ ra file tạm, chỉ cho Claude thấy dòng lỗi + 100 dòng cuối. Giữ nguyên mã thoát.
# Đề xuất 5, 2026-11-26, theo https://code.claude.com/docs/en/costs
# Bỏ qua 1 lần: thêm "#full" vào cuối lệnh. Tắt hẳn: xoá mục PreToolUse trong ~/.claude/settings.json.
import json, re, sys

try:
    d = json.load(sys.stdin)
except Exception:
    sys.exit(0)

if d.get("tool_name") != "Bash":
    sys.exit(0)
ti = d.get("tool_input") or {}
cmd = ti.get("command") or ""

PATTERN = re.compile(
    r"(^|[\s;&|(])("
    r"pytest|python -m pytest|npm (test|run (build|test))|npm (install|ci|i)\b|yarn (test|build|install)|"
    r"pnpm (test|build|install)|pip install|go test|cargo (build|test)|ffmpeg|next build|vercel build"
    r")", re.I)

if "#full" in cmd or "tail -" in cmd or "| head" in cmd or "cat-ket-qua" in cmd or not PATTERN.search(cmd):
    sys.exit(0)

wrapped = (
    'LOG="$(mktemp -t ketqua-XXXX.log)"; '
    "( " + cmd + "\n) > \"$LOG\" 2>&1; EC=$?; "
    'N=$(wc -l < "$LOG"); '
    'if [ "$N" -le 120 ]; then cat "$LOG"; else '
    'echo "[da cat bot: $N dong, ban day du o $LOG]"; '
    'grep -inE "error|fail|traceback|exception" "$LOG" | head -30; '
    'echo "--- 100 dong cuoi ---"; tail -n 100 "$LOG"; fi; exit $EC'
)
new_input = dict(ti)
new_input["command"] = wrapped
# ensure_ascii=True: chữ có dấu được mã hoá \uXXXX, tránh lỗi bảng mã Windows khi in ra.
print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "updatedInput": new_input}}, ensure_ascii=True))
