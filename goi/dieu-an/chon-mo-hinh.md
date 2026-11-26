# Bảng chọn mô hình
Mục đích: việc dễ không đốt token của mô hình đắt; việc khó không bị lỗi vì mô hình nghĩ nông.

## 3 mức
| Mức | Mô hình | Dùng cho | Dấu hiệu |
|---|---|---|---|
| Dễ | `haiku` | tra cứu, tìm file, đọc rồi tóm tắt, đổi tên, làm theo mẫu có sẵn, kiểm tra trạng thái | đầu ra đã rõ, có mẫu, sai cũng sửa nhanh |
| Thường | `sonnet` | viết nội dung, sửa web, làm theo skill có sẵn, chỉnh code nhỏ, báo cáo định kỳ | có quy trình/skill, 1 chủ đề, ít quyết định |
| Khó | `opus` (nghĩ sâu) | thiết kế hệ thống/agent, sửa lỗi đã hỏng ≥2 lần, việc nhiều bước phụ thuộc nhau, chạm tiền/dữ liệu quan trọng | chưa có cách làm, nhiều đánh đổi, sai thì đắt |

Chế độ ghép `opusplan`: Opus lúc lên kế hoạch, tự chuyển Sonnet lúc làm — hợp cho việc khó mà phần làm tay chân nhiều.
Mức nghĩ (effort): chọn thấp nhất làm được — low cho việc nhanh/lặp, medium mặc định, high cho sửa lỗi cần kiểm kỹ. Token "nghĩ" tính tiền như token trả lời.
Phân vân giữa hai mức thì chọn mức thấp hơn, nhưng đã gặp lỗi lặp là lên mức ngay.

## Luật đổi mức
- Lên mức: sửa cùng một lỗi 2 lần chưa xong, hoặc người dùng chê kết quả nông → chuyển phần khó sang `opus`.
- Xuống mức: việc lặp lại đã chạy ổn ≥3 lần → hạ `sonnet`/`haiku`; lịch tự chạy luôn dùng mức thấp nhất làm được.
- Agent con: luôn ghi rõ `model`. Tìm/đọc/quét → `haiku`; làm theo hướng dẫn, viết, sửa → `sonnet`; chỉ phần cần suy luận sâu → `opus`.
- Phiên đang mở không đổi mô hình giữa chừng; muốn đổi thì bàn giao rồi mở phiên mới đúng mức.

## Chấm lại (Diệu An, trong Kaizen)
Diệu An tìm phiên `opus` làm việc dễ (lãng phí) và phiên `haiku`/`sonnet` làm việc khó mà bị chỉnh nhiều (nghĩ nông); lệch lặp lại thì đề xuất sửa bảng này qua Kaizen. Bạn được tự sửa bảng này cho hợp với mình.
