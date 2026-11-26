# Diệu An — trợ lý tự học cho Claude Code

Diệu An giúp Claude của bạn **mỗi ngày một giỏi hơn theo đúng cách bạn làm việc**:

- **16:00 hằng ngày** đọc lịch sử chat và "hộp thư bài học" (các chat tự ghi khi bạn chỉnh Claude), rút ra luật ngắn, đóng gói vào `bai-hoc-chung.md` — mọi chat sau đều tự nạp.
- **Kaizen**: mỗi ngày đưa đúng 2 ý cải tiến có bằng chứng (bật/tắt bằng file `kaizen/BAT`).
- **Cảnh báo tốn token** ngay trong chat: phiên quá 30 lượt, một lượt tốn quá 100.000 token, một lượt tự chạy quá 1 triệu token.
- **Cắt kết quả lệnh dài** (cài gói, test, build) chỉ còn dòng lỗi + 100 dòng cuối.
- **Thanh trạng thái**: mô hình đang dùng + % ngữ cảnh, nhắc mở chat mới khi quá 50%.
- **Bảng chọn mô hình** haiku / sonnet / opus theo độ khó của việc.

Mọi dữ liệu nằm trên máy bạn. Gói không gửi gì ra ngoài.

## Cài (một câu)
Mở **Claude Code** (dòng lệnh hoặc tab Code trong app Claude) và nói:

> Cài Diệu An từ https://github.com/Songtran-vn/dieu-an — làm theo file CAI-DAT.md trong repo.

Claude sẽ tự soát mã, chép file, gộp cấu hình, báo chi phí token của lịch 16:00 và hỏi bạn đúng một lần trước khi bật.

## Cập nhật về sau
Nói: **"cập nhật Diệu An"**. Claude kéo bản mới, giữ nguyên bài học riêng của bạn, và hỏi bạn có muốn nhận thêm bài học chung mới không.

## Cần có
Claude Code, Python 3.8+, git (hoặc tải zip). Chạy được trên Windows, macOS, Linux.

## Gỡ
Nói với Claude: "gỡ Diệu An theo mục Gỡ trong ~/.claude/dieu-an/CAI-DAT.md".
