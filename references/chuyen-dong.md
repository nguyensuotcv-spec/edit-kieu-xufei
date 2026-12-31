# Bộ chuyển động (animation) đang dùng

Mỗi mục có sẵn trong `scripts/aves.py`. Số khung tính ở 30 hình mỗi giây.

| Tên | Khoá trong kịch bản | Chạy thế nào | Tiếng đi kèm |
|---|---|---|---|
| Chữ khoá trượt vào | `chu` có `khoa` | Lên 60 px và rõ dần trong 9 khung, rồi đứng yên, tắt thẳng | Bụp nhỏ, xoay vòng 3 tiếng |
| Dòng dẫn | `chu` có `dan` | Lên 40 px, 9 khung, vào cả cụm một lần | Không |
| Icon bật | `icon` của chữ khoá | Chậm hơn chữ 2 khung, nở 60% quá 108% về 100% trong 7 khung | Chung tiếng với chữ |
| Cụm chủ đề | `chu_de` | Số và dòng dẫn vào trước, chữ khoá vào đúng từ được đọc | Bụp nhỏ, rồi chuông chủ đề nốt cao dần |
| Viên mốc | `vien` | Rõ dần 6 khung, từng viên theo lời | Bụp nhỏ |
| "0 đến 1" | `ten_series` | Từng từ trồi lên đúng lúc đọc. `sau_dau: true` thì trồi từ sau đầu, nền tối nhẹ phía sau | Hai nốt tinh, lần nào cũng đúng tiếng này |
| Logo AVES | `logo` | Biểu tượng bật nở 8 khung có quầng lime, chữ AVES quét ra 12 khung, vệt sáng chạy qua một lần | Tiếng logo riêng |
| Nút Theo dõi | `theo_doi` | Nút nở, con trỏ tới bấm đúng từ, đổi sang "Đang theo dõi" có dấu tích | Bụp, tách, ting đôi |
| Ảnh trượt | `anh` | Trượt ngang vào 12 khung có nhoè, rồi tiến 5% rất chậm suốt lúc giữ | Vút theo hướng trượt |
| Zoom người | `zoom` | Xem `quy-tac-aves.md` mục 4 | Không |
| Đoạn kết | `ket` | Nền mờ và tối trong 18 khung, chữ và logo hiện lần lượt | Hai nốt tinh, logo |

Muốn thêm kiểu thì lấy từ `chu.md` mục 4 và `tram-canh.md` (học từ Xu Fei), hỏi người dùng trước, mỗi video thêm tối đa một kiểu mới. Kiểu đã bị chê, không dùng lại: Gõ chữ siêu nhanh, thẻ chủ đề kín màn, chữ nhảy từng từ khắp khung, chuỗi ảnh nhảy nhịp.
