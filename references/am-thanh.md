# Sound effect và nhạc nền

## 0. Áp dụng cho AVES (đè lên các mục dưới, `aves.py` tự gắn)
| Hình | Tiếng | Bậc so với giọng lúc đó |
|---|---|---|
| Logo AVES | `logo` | −2 dB |
| Chữ khoá của chủ đề 1 đến 4 | `chu_de_1` đến `chu_de_4`, nốt cao dần | −4 |
| "0 đến 1" | `hai_not_tinh`, không dùng cho việc khác | −4 |
| Viên mốc | `bup_nho_1` đến `3` | −6 |
| Ảnh vào | `vut_anh_trai`, `vut_anh_phai` theo hướng; có thể dùng `vut_tram`, `bup_gio` | −7 |
| Chữ khoá | `bup_nho_1` đến `3` xoay vòng | −8 |
| Nút Theo dõi | `bup_nho_2`, `tach`, `ting_doi` | −8 đến −11 |
| Dòng dẫn, zoom, đổi góc | Không tiếng | |

- Người dùng muốn dày hơn Xu Fei: Logo, chủ đề, chữ khoá, ảnh đều có tiếng. Nhưng phải nhẹ: Từng bị chê "sound nặng", "nhạc mạnh thế".
- Một hai chỗ đắt trong bài có thể đổi `tieng` của chữ khoá: `xoet_giay` cho đánh đổi, `chuong_am` cho thành quả, `chuong_chay_len` cho câu chốt cuối.

### Nhạc nền cho AVES
- **Nhẹ nhàng, tươi, có nhịp**: Khoảng 95 đến 120 nhịp mỗi phút, giọng trưởng, guitar, piano, marimba hoặc điện tử mềm, trống nhẹ, không lời. Tránh ballad, piano chậm, đàn dây buồn, nhạc hùng tráng, nhạc dồn dập.
- Dưới giọng 20 đến 25 dB. Hook 1 đến 3 giây đầu mỏng, rồi nhạc mới vào đủ.
- **Phải miễn phí bản quyền và dùng được cho doanh nghiệp.** Đăng TikTok thì ưu tiên Commercial Music Library của TikTok: TikTok không cho doanh nghiệp dùng thư viện nhạc thường vào mục đích thương mại. Pixabay Music cho dùng thương mại, không bắt ghi nguồn, nhưng có bài vẫn bị YouTube báo Content ID. Đọc giấy phép của **từng bài** ở thời điểm tải.
- Chọn 3 bài, cho người dùng nghe rồi mới chốt. Hỏi trước khi tải. Lưu `nhac_nguon.txt`: Tên bài, tác giả, link, giấy phép, ngày tải.
- Không có bài hợp thì dùng nhạc tự soạn (`scripts/mau_tap_1/nhac_nhanh.py`), không vướng bản quyền. Tập 1 dùng cách này.

Số đo từ sóng âm 11 video. **Tên tiếng là suy từ hình phổ**, riêng "xoẹt giấy" đã được người dùng nghe xác nhận. Trang nghe thử tạo bằng `python3 scripts/tieng.py <thư mục> --trang nghe.html`.

## 1. Mỗi loại hình một loại tiếng
| Tiếng (file) | Gắn với | Số đo | Ví dụ |
|---|---|---|---|
| Tách `tach` | Viên nhãn mở | 10 đến 25 ms, 4 đến 8 kHz | 121553 giây 26,69; 28,44; 30,48 |
| Tách đôi `tach_doi` | Viên quan trọng, đồ vật hiện, về lại cảnh người | Hai cú cách 70 đến 90 ms | 508434 giây 4,35; 196818 giây 7,22 |
| Xoẹt giấy `xoet_giay` | Khung trượt ngang nhường chỗ cho chữ | 65 ms, 1 đến 8 kHz, bật tức thì | 508434 giây 5,15 |
| Ting `ting` | Nhãn đánh số ý, tin vui | Nốt gần 4 kHz, vút lên trong 45 ms | 508434 giây 6,79; 10,82 |
| Ting đôi `ting_doi` | Chữ khoá mở ý | 2,6 rồi 3,2 kHz, cách 80 ms, lệch hai tai, ngân 0,7 giây | 525141 giây 12,70; 491474 giây 21,80 |
| Hai nốt tinh `hai_not_tinh` | Tên sản phẩm, tên series, lặp y hệt mỗi lần | 1,1 và 4,2 kHz, cách 150 ms | 121553 giây 16,95 và 50,20; 196818 giây 5,08 |
| Chuông ấm `chuong_am` | Chữ khoá nói kết quả | Chùm 1,1 đến 1,6 kHz, ngân 0,9 giây | 525141 giây 21,65; 25,80 |
| Lấp lánh `lap_lanh` | Chữ đẹp nhất, có hạt sáng | Hạt 8 đến 12 kHz dâng 0,3 giây rồi chùm nốt 2 đến 3,5 kHz | 525141 giây 2,00; 121553 giây 39,65 |
| Chuông chạy lên `chuong_chay_len` | Khoảnh khắc lớn, bất ngờ | Các nốt 2,0 đến 4,2 kHz nối nhau trong 0,25 giây | 990101 giây 50,65; 147591 giây 27,45 |
| Vút trầm `vut_tram` | Cú loé, phóng rất lớn | Dưới 400 Hz đến 1 kHz, ở hai bên, trước đỉnh sáng 0,1 đến 0,3 giây | 426901 giây 3,85; 525141 sáu lần |
| Bụp gió `bup_gio` | Chữ lao ngang | 60 đến 80 ms | 426901 giây 20,57; 32,08; 35,65 |
| Pốc `poc` | Icon, nhãn nhỏ bật ra | 20 đến 30 ms, 300 đến 900 Hz | 426901 giây 7,60 đến 7,97 |
| Bụp mềm `bup_mem` | Chữ cảm xúc nở | 0,5 đến 1,5 kHz, 80 ms | 121553 giây 6,55; 45,87 |
| Màn trập `man_trap` | Ảnh chụp | Hai vạch cách 50 ms, trước hình khoảng 0,1 giây | 147591 giây 3,28; 901319 giây 36,89 |

Hay nhất là **tiếng thật của vật**: Tiếng gắn sạc (508434 giây 0,45), chuông tìm đồ (162192 giây 15,53), cụng ly (426901 giây 7,00), đồng hồ tích tắc dưới câu hỏi về thời gian (121553 giây 0,49).

## 2. Chỗ KHÔNG có tiếng
Đa số cú cắt cảnh. Đa số chữ trồi sau đầu. Dòng dẫn, dòng phụ. Cú zoom thường. Hai ô chia đôi trượt vào. Nếu mọi thứ đều kêu thì không tiếng nào có nghĩa.

## 3. Mật độ và độ to
- 1,5 đến 5,4 tiếng mỗi 10 giây, phần lớn bài nằm trong 2 đến 4. Người ngồi nói thì chọn 2 đến 3.
- Không dùng một tiếng ngân hai lần liền, thay phiên ting đôi, chuông ấm, lấp lánh. Riêng tên sản phẩm luôn một tiếng.
- Đỉnh tiếng thấp hơn đỉnh giọng khoảng 10 đến 20 dB. Trong CapCut, bộ tiếng này bắt đầu ở mức 0,2 đến 0,35 rồi chỉnh bằng tai. Người dùng từng chê tiếng nặng, nên thà nhỏ.
- Tiếng trùng khung với hình, hoặc trước tối đa 0,1 giây. Vút trầm thì đỉnh tiếng trùng khung trắng nhất.

## 4. Nhạc nền
| Việc | Số đo |
|---|---|
| Nhịp | Phần lớn 102 đến 133 nhịp mỗi phút; hai bài chậm 83 và 88; thẻ tìm đồ đếm được 80 hoặc 160 |
| Độ to | Lúc ngừng lời, dải giữa (300 đến 3400 Hz) dưới giọng **25 đến 38 dB** |
| Chất | Không lời, sáng, đệm phím hoặc điện tử nhẹ, trống trầm tròn |

**Nhạc được dàn dựng, không thả một mạch:**
1. **Hook trước, trống sau.** Không nhạc trong hook (508434 tới 1,10; 121553 tới 3,43), hoặc nhạc mỏng chưa trống (426901 tới 4,70; 491474 tới 2,67; 196818 nhạc đục tới 0,97).
2. **Rút trống rồi trả lại** đúng lúc sang ý (491474 giây 16,4 rồi 18,65; 426901 giây 14,6 rồi 20,3).
3. **Hụt 0,2 đến 0,45 giây** ngay trước câu bất ngờ (196818 giây 12,50; 990101 giây 40,40).
4. **Tắt hẳn** cho tin quan trọng nhất (181140 giây 5,1 đến 7,0) hoặc cú bẻ lái (901319 giây 11,77 đến 12,70).
5. **Kết**: Đóng bộ lọc tiếng cao (901319 giây 42,7), ngân nhỏ dần cùng hình.

Cắt cảnh không cần bám từng phách, chỉ các mốc lớn trùng trống.

## 5. Bản quyền
Không lấy nhạc hay tiếng của Xu Fei, Xiaomi. Dùng bộ tự tổng hợp, hoặc nhạc trong kho thương mại của CapCut, TikTok.
