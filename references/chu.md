# Chữ

> Phần học từ Xu Fei. Dựng cho AVES mà khác nhau thì theo `quy-tac-aves.md`.

Mã trong ngoặc là 6 số cuối của video, kèm giây. Bảng đầy đủ từng chữ nằm trong `11-video/`.

## 1. Bốn vai chữ, không trộn
| Vai | Hình dáng | Cỡ (khung 1080x1920) | Chỗ đứng |
|---|---|---|---|
| **Dẫn** | Trắng, đứng, nét vừa, bóng rất mỏng | 50 đến 60 px, bằng 1/2 đến 1/4 chữ khoá | Giữa, ngay trên đầu, y 320 đến 460 |
| **Khoá** | Đậm, nghiêng khoảng 10 độ (có bài dùng đứng) | Bề ngang 600 đến 970 px, chữ càng ngắn càng to | Dưới dòng dẫn, y 300 đến 450 |
| **Phụ** | Như dẫn | 50 px | Dưới chữ khoá, lệch phải |
| **Viên nhãn** | Nền trắng, bo tròn hết, chữ đen đậm | Cao 83 đến 102 px | Trong dòng dẫn, dưới phải chữ khoá, hoặc cạnh vật đang cầm |

Đọc nối dẫn, khoá, phụ phải thành một câu trọn. Chữ khoá là tính từ, tên riêng, kết quả hoặc con số, không phải cả câu.

## 2. Chữ nằm SAU người và vật (dấu hiệu rõ nhất của kiểu này)
Thấy ở 7 trên 11 video: 508434 (3,43 và 11,17), 162192 (3,10; 6,53; 31,10), 121553 (12,30; 16,97), 426901 (6,77; 49,17), 147591 (20,37), 901319 (27,0; 44,25), 525141 (36,07; 46,97).
- Ba lớp từ dưới lên: Hình gốc, chữ khoá, người đã tách nền. Dòng dẫn và phụ nằm trên cùng.
- Chữ bắt đầu khuất sau đầu, trồi lên 110 đến 270 px trong 6 đến 8 khung, hãm ở cuối. Đứng yên thì chỉ chân chữ hơi khuất sau tóc, hoặc nằm hẳn phía trên đầu. Người xem phải đọc được toàn bộ chữ.
- Sau vật cũng được: Chữ chui lên từ mép điện thoại, mép thẻ ảnh (147591 giây 14,15), mép tivi (990101 giây 19,93).
- Làm bằng `scripts/tach_nguoi.swift` (chỉ tách đúng đoạn có chữ, thường 1 đến 4 giây, vì file nặng khoảng 32 MB mỗi giây). Trong CapCut làm tay thì nhân đôi clip người, đặt lên trên lớp chữ, chọn Xoá nền.
- Lớp người tách phải cùng zoom, cùng vị trí với lớp gốc. Lệch một chút là viền lộ ngay.

## 3. Dòng dẫn nhường chỗ
Thấy ở 426901 (8 lần), 990101 (8,80; 39,53; 58,00), 181140 (3,37), 121553 (19,20; 45,73).
Dòng dẫn đứng giữa. Ngay trước từ khoá, nó nhích lên 60 đến 215 px (có khi kèm sang trái) trong 4 đến 6 khung, chữ khoá vào đúng chỗ vừa trống. Hai chuyển động nối nhau nên trông như chữ khoá đẩy chữ dẫn.

## 4. Các kiểu vào
| Kiểu | Cách chạy | Khung | Hợp với | Ví dụ |
|---|---|---|---|---|
| Trồi sau đầu | Mục 2 | 6 đến 8 | Tên series, tên chủ đề, ý chính | 508434 giây 3,43 |
| Trồi và rõ dần | Lên 40 đến 120 px, mờ thành rõ | 5 đến 8 | Mặc định | 491474 giây 5,67 |
| Nở | 65% lên 100%, rõ dần | 5 đến 8 | Cảm xúc, tin lớn | 196818 giây 3,88 |
| Bật nở có nảy | Rất nhỏ, quá 110%, về 100% | 6 đến 10 | Câu vui, bất ngờ | 525141 giây 11,17 |
| Lao ngang | Từ mép trái hoặc phải, có nhoè chuyển động, lố rồi về | 3 đến 7 | Hành động, nơi chốn | 426901 giây 29,27 và 32,20 |
| Quét lộ | Mép mờ mềm chạy trái sang phải | 5 đến 6 | Ngày giờ, thông tin | 901319 giây 31,10 |
| Bật đèn | Vệt nhoè, nét chói có quầng, dịu lại | 5 đến 8 | Tên quan trọng | 901319 giây 2,12 |
| Gõ từng chữ | Mỗi chữ cái 1 đến 3 khung, có thể kèm con trỏ khối | 4 đến 25 | Tên riêng, câu hỏi | 901319 giây 35,27 |
| Từng từ theo lời | Mỗi từ hiện đúng lúc đọc | Theo lời | Liệt kê | 491474 giây 7,90 |
| Viên mở ngang | Viên hẹp nở rộng, chữ lộ theo | 3 đến 8 | Viên nhãn | 121553 giây 21,87 |
| Viên thay ruột | Viên co về giữa, nở ra chữ mới | 4 và 4 | Liệt kê ba ý | 121553 giây 26,73 |

- Trong một video, đổi kiểu vào giữa các chữ khoá, nhưng giữ font, màu, chỗ đứng. Đó là lý do nhìn phong phú mà không rối.
- Chữ ra: Cắt thẳng cùng hình. Chỉ mờ dần ở cuối bài, và chữ mờ trước hình.
- Dòng dẫn thường hiện ngay hoặc rõ dần 3 đến 5 khung, không làm trò.

## 5. Màu, quầng sáng
- Nền tối: Chữ khoá trắng hoặc vàng. Nền sáng: Màu đậm lấy từ sản phẩm (xanh tím ngả đen ở 121553, 196818; cam cờ ở 147591).
- Cả bài một màu nhấn. Dòng dẫn có thể tô màu nhấn 1 đến 3 từ ngay trong câu (147591 giây 8,37).
- Quầng sáng dày để dành cho một từ đẹp nhất bài, kèm hạt lấp lánh (147591 giây 27,30). Các chữ khác bóng mỏng.

## 6. Chữ gắn vào hình
- Viên nhãn cạnh vật đang cầm, nghiêng 5 độ, bám theo tay (525141 giây 8,23).
- Chữ theo phối cảnh của vật (508434 giây 13,07).
- Icon nhỏ cạnh chữ khoá: Chìa khoá, túi, con mắt, cốc bia (162192 giây 2,30; 121553 giây 8,85; 426901 giây 6,77). Icon vào lệch chữ 1 đến 3 khung.
- Nhãn mục đứng yên suốt một ý, y khoảng 195 (426901 giây 10,37 đến 22,0).
- Chữ khoá giữ nguyên qua nhiều cú cắt để nối cảnh (121553 giây 17,0 đến 21,8).

## 7. Mật độ
Hook dày nhất. Trong bài, khoảng 3 đến 5 giây một chữ khoá, có đoạn 9 giây chỉ có dòng dẫn. Không bao giờ hai chữ khoá cùng nhấn một lúc.
