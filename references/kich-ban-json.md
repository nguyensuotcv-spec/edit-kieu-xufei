# Định dạng kịch bản cho xf.py

Giờ tính bằng giây. Toạ độ theo khung 1080x1920. Đường dẫn file tính từ chỗ đặt file JSON.

```json
{"ten": "...", "mau_nhan": "#D8E64A", "am_tieng_dong": 0.25, "canh": [...], "chu": [...]}
```

## canh (phải nối khít nhau, bắt đầu từ 0)
Chung: `t`, `den`, `loai`, `chuyen` (`cat` mặc định, hoặc `loe`), `zoom` [đầu, cuối], `tieng` (tên file trong assets/tieng, chỉ dùng khi có cờ --tieng).

| loai | Trường riêng | Ghi chú |
|---|---|---|
| `nguoi` | `file`, `tu` (giây bắt đầu trong clip), `phong` (ví dụ 1.25: Phóng máy 0,13 giây) | Bỏ `file` nếu clip người dẫn đã có sẵn trong dự án: Công cụ để trống, khi đó `phong` và `zoom` phải tự đặt trong CapCut |
| `clip` | Như trên | Clip không tiếng, tự phủ kín khung |
| `anh` | `file`, `tam` [x, y] tâm cắt từ 0 đến 1, `soi` [x, y, độ phóng, giây bắt đầu] | Phủ kín khung |
| `anh_khung` | `file`, `nhan`, `y`, `nen` (`anh` hoặc mã màu), `vao` (`truot` hoặc `khong`) | Ảnh nguyên khung, nền lấy màu từ ảnh |
| `the` | `cac_the`: [{`file`, `t`}], `cao`, `nen` | 1 đến 3 thẻ bo góc, trượt từ trái |
| `luoi` | `cac_anh`: 4 file, `nen` | Lưới 2x2 |
| `tach_nen` | `file` PNG đã tách nền, `nen_file`, `nhan`, `y`, `y_nhan` | Viền trắng tự thêm |
| `nen` | `nen` | Nền trơn để đặt đồ hoạ riêng |

## chu (mỗi mục là một trong bốn kiểu)
| Kiểu | Trường |
|---|---|
| Sub | `t`, `den`, `sub`, `y` |
| Cụm chữ khoá | `t`, `den`, `khoa`, `dan`, `phu`, `so`, `y`, `vao` (`phai`, `trai`, `phong`, `go`, `hien`), `mau` (true: Dùng màu nhấn), `nghieng`, `lon` (cỡ tối đa), `t_khoa` và `t_phu` (giờ đọc tới phần đó) |
| Viên nhãn | `t`, `den`, `vien`: [...], `moc`: [giờ từng viên], `y` |
| Cột chữ | `t`, `den`, `cot`: [...], `moc`, `x` (mép căn), `can` (`phai` hoặc `trai`), `y` |

`kiem` báo **LỖI** (phải sửa: Tràn lề, chữ đè, cảnh hở) và **NHẮC** (lệch khỏi kiểu mẫu, cân nhắc). Nó không biết mặt người ở đâu, nên phải nhìn bảng `xem` để chắc chữ không che mặt.
