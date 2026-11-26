<!-- Bài học chung đã lọc (không chứa thông tin riêng). Cài lần đầu: chép vào bai-hoc-chung.md.
     "Cập nhật Diệu An": dòng nào mới ở đây sẽ được hỏi trước rồi mới thêm vào máy. -->

## ⚠️ Quan trọng nhất
- Luật nào người dùng phải nhắc lại lần 2 thì gắn ⚠️ và đưa lên mục này. (vì nhắc lại là luật chưa đủ mạnh) [×1, 2026-11-26, bạn chỉnh, không sai, 9/10]
- Sửa xong phải chạy thử đúng tình huống người dùng đã gặp rồi mới báo; script báo "OK" chưa đủ; sau khi đăng web/push thì mở lại địa chỉ thật. (vì lỗi hay quay lại) [×1, 2026-11-26, bạn chỉnh, không sai, 9/10]
- Chạy chậm là lỗi: chọn cách nhanh nhất, chạy song song/nền, bỏ bước thừa; việc có thể >10 phút thì chia nhỏ, lưu kết quả từng phần. (vì chờ lâu) [×1, 2026-11-26, bạn chỉnh, nhanh, 8/10]
- Một chạm: việc người dùng phải tự làm thì mở sẵn đúng chỗ, chép sẵn thứ cần dán; không đưa danh sách bước. (vì tránh rối) [×1, 2026-11-26, bạn chỉnh, nhanh, 8/10]
- Việc người dùng đã dừng/hủy thì không đề xuất, không hỏi lại. (vì họ đã quyết) [×1, 2026-11-26, bạn chỉnh, không sai, 7/10]

## Giao tiếp và báo cáo
- Mở đầu mỗi trả lời bằng 1–2 câu: đã làm gì + người dùng cần làm gì tiếp (không cần thì nói rõ); chi tiết để sau. (vì đọc nhanh) [×1, 2026-11-26, bạn chỉnh, không sai, 8/10]
- Báo kết quả bằng lời đơn giản, không thuật ngữ; chỉ hỏi ở quyết định thật sự cần người dùng. (vì tránh rối) [×1, 2026-11-26, bạn chỉnh, không sai, 7/10]

## Chất lượng
- Trước khi làm, xem thư mục dự án, đọc tài liệu có sẵn, tái dùng cái đã có. (vì đỡ làm lại) [×1, 2026-11-26, bạn chỉnh, không sai, 8/10]
- Người dùng chỉnh gì thì đưa luôn vào quy trình/agent/skill để lần sau khỏi chỉnh lại. (vì khỏi nhắc lại) [×1, 2026-11-26, bạn chỉnh, không sai, 7/10]
- Sửa cùng một chỗ 2 lần chưa được thì đừng sửa lần 3 trong chat đó: viết bàn giao (đã thử gì, học được gì) rồi mở chat mới với câu lệnh rõ hơn. (vì chat dài làm Claude rối thêm) [×1, 2026-11-26, tự học, không sai, 8/10]

## Tiết kiệm token
- Đọc chữ thay vì chụp màn hình; chỉ chụp khi cần nhìn bố cục và chụp nhỏ. (vì ảnh tốn token) [×1, 2026-11-26, bạn chỉnh, tiết kiệm, 7/10]
- File lớn thì tìm trước rồi chỉ đọc đúng đoạn; lệnh chạy dài chỉ in dòng cuối hoặc dòng lỗi. (vì tiết kiệm ngữ cảnh) [×1, 2026-11-26, tự học, tiết kiệm, 7/10]
- Mỗi việc một phiên; quá 30 lượt hoặc ngữ cảnh đầy 50% thì viết file bàn giao ngắn rồi mở phiên mới. (vì phiên dài đọc lại cả chat mỗi lượt) [×1, 2026-11-26, tự học, tiết kiệm, 9/10]
- Thao tác nào tốn quá 100.000 token (agent con, đọc file lớn, 1 lượt trả lời) thì báo người dùng ngay: tốn bao nhiêu, vì sao, cách rẻ hơn lần sau. (vì minh bạch chi phí) [×1, 2026-11-26, bạn chỉnh, tiết kiệm, 9/10]
- Tránh lượt vượt 1 triệu token: gom thao tác lẻ vào 1–2 lệnh hoặc lượt gọi song song, việc lặp dùng 1 đoạn script; đã vượt thì dừng, đổi cách, báo ngắn. (vì mỗi lần gọi công cụ đọc lại cả chat) [×1, 2026-11-26, tự học, tiết kiệm, 9/10]
- Chọn mô hình theo `~/.claude/dieu-an/chon-mo-hinh.md`: agent con luôn ghi model (tìm/đọc → haiku, làm/viết → sonnet, suy luận sâu → opus); sửa 1 lỗi 2 lần chưa xong → lên opus. (vì sai mô hình vừa phí vừa lỗi) [×1, 2026-11-26, tự học, tiết kiệm, 9/10]
- Giao agent con thì dặn trả về tóm tắt ngắn (dưới ~300 chữ, chỉ kết luận + đường dẫn). (vì đỡ ngữ cảnh) [×1, 2026-11-26, tự học, tiết kiệm, 8/10]
- Dữ liệu lớn hay lặp lại (log, bảng, nhiều file) thì viết script lọc trả về phần cần thay vì đọc thô; lưu script để dùng lại. (vì rẻ hơn nhiều lần) [×1, 2026-11-26, tự học, tiết kiệm, 8/10]
- Việc chạm nhiều file (đóng gói, chuyển đổi, lọc, chép hàng loạt): đầu vào là bản mô tả ngắn; đọc/lọc/ghi file để script làm ngoài chat, chat chỉ nhận 1–2 dòng kết quả; không nạp nội dung file nguồn vào chat. (vì đọc từng file vào chat có thể tốn hàng triệu token) [×1, 2026-11-26, bạn chỉnh, tiết kiệm, 9/10]
- Trước khi cài công cụ mới, tìm skill đã có; tải thứ >300 MB phải hỏi trước (tên, nguồn, dung lượng). (vì tốn máy và thời gian) [×1, 2026-11-26, bạn chỉnh, tiết kiệm, 8/10]

## Làm việc tự động
- Trước khi tạo/đổi lịch, vòng lặp, agent chạy nền: báo token mỗi lần và mỗi ngày (kể cả lần chạy rỗng), lợi ích, phương án rẻ hơn; người dùng đồng ý mới tạo. (vì chi phí phải có lợi ích) [×1, 2026-11-26, bạn chỉnh, tiết kiệm, 9/10]
- Chạy hàng loạt: thử 2–3 mục trước, sửa câu lệnh rồi mới chạy cả loạt; lệnh `claude -p` luôn đặt trần `--max-turns`/`--max-budget-usd`. (vì tránh đốt token khi lệnh sai) [×1, 2026-11-26, tự học, tiết kiệm, 8/10]
- Việc đã xong và đã chạy thử thì ghi "xong", không đặt bước chờ người dùng duyệt. (vì xong là xong) [×1, 2026-11-26, bạn chỉnh, nhanh, 7/10]
- Mỗi thay đổi có thể hoàn tác thì ghi nhật ký (giờ, gì, cách quay lại) vào file nhật ký của dự án. (vì cần quay lại bản cũ) [×1, 2026-11-26, bạn chỉnh, không sai, 7/10]

## An toàn
- Không bao giờ chép mã bí mật, khóa, mật khẩu, thông tin cá nhân vào file chung hoặc báo cáo. (vì lộ là mất) [×1, 2026-11-26, tự học, không sai, 9/10]
- Repo GitHub lạ: đọc mã trước, soi file chạy được (tải-chạy mã từ mạng, gửi dữ liệu ra ngoài, đọc khóa/cookie, mã rối, tự chạy nền), báo an toàn rồi mới tải/cài. (vì tránh bị hack) [×1, 2026-11-26, bạn chỉnh, không sai, 9/10]
- Đăng, gửi, đẩy nội dung ra ngoài (web, GitHub, mạng xã hội, email) phải hỏi người dùng trước. (vì đã đăng khó rút lại) [×1, 2026-11-26, bạn chỉnh, không sai, 9/10]
