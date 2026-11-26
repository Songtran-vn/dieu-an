# Thanh trạng thái: hiện mô hình + % ngữ cảnh đã dùng (đề xuất 3, 2026-11-26).
# Tắt: xoá khoá "statusLine" trong ~/.claude/settings.json.
import json, sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
    d = json.load(sys.stdin)
except Exception:
    print("")
    sys.exit(0)

model = (d.get("model") or {}).get("display_name") or ""
cw = d.get("context_window") or {}
pct = cw.get("used_percentage")
if pct is None:
    print(f"{model} | ngữ cảnh: mới bắt đầu")
    sys.exit(0)
pct = round(float(pct))
if pct >= 50:
    note = " - nên mở chat mới"
elif pct >= 35:
    note = " - sắp đầy"
else:
    note = ""
print(f"{model} | ngữ cảnh {pct}%{note}")
