# Quy tắc cho clip anh Thanh, AVES

Chốt theo video người dùng duyệt ngày 31/12/2026 (dự án "a Thanh chuẩn TikTok"). File này đè lên mọi file học từ Xu Fei khi khác nhau. `scripts/aves.py` đã cài sẵn mọi số ở đây.

Kênh: Series "Hành trình từ 0 đến 1", anh Thanh ngồi nói chính diện. Video phải nhìn chuyên nghiệp như Xu Fei nhưng **sạch, không chồng hiệu ứng**.

## 1. Bất biến: Video nào cũng có
| Thành phần | Thông số |
|---|---|
| Lớp nền xanh AVES chuyển êm | Phủ từ giây 0 tới hết, màu (27, 40, 92). Mỏng 12% ở giữa nên mặt vẫn tươi, tan dần đậm lên 44% ở mép trên (từ y 620) và 50% ở mép dưới (từ y 1380). Không vạch, không che mặt |
| Dòng series | "Series hành trình từ 0 đến 1 cùng AVES", 24 px, trắng, "0 đến 1" màu lime. Mép trái x 126, y 190. Dưới là "TẬP N" in hoa 22 px, y 224. Hiện từ giây 0, tắt khi vào đoạn kết |
| Bộ tiếng | `assets/tieng/xufei/`, gắn theo bảng ở `am-thanh.md` mục 0 |
| Bộ chuyển động | Danh mục ở `chuyen-dong.md`, không tự chế thêm kiểu mới khi chưa hỏi |
| Zoom hai cỡ | Mục 4 |
| Lớp riêng | Mọi thứ hiện ra là một thành phần riêng trong CapCut, mục 6 |
| Đoạn kết | 2,6 giây: Khung cuối của anh Thanh mờ và tối dần, hiện "Hành trình khởi nghiệp từ", "0 đến 1", logo AVES |

## 2. Khung hình
- Giữ đúng khung bản quay, anh Thanh ở giữa. Không cắt lệch người để chèn chữ, không làm cảnh riêng chỉ có chữ (người dùng chê nhìn công nghiệp). Ảnh phủ kín thì được.
- Vị trí trong khung gốc Tập 1: Đầu x 380 đến 690, y 610 đến 1040, micro cài áo quanh (480, 1200). Tập mới quay khác thì đo lại rồi đặt `neo` (đỉnh đầu) và `dau` trong kịch bản.
- Vào thẳng câu chào, không intro.

## 3. Chữ
| Vai | Kiểu | Cỡ | Chỗ |
|---|---|---|---|
| Dẫn | Montserrat ExtraBold, trắng, đứng, viết thường | 50 đến 54 | y 320, ngay trên chữ khoá |
| Khoá | Montserrat ExtraBold, lime `#DDE836`, nghiêng 10 độ, in hoa | 100 đến 150, từ ngắn thì to | y 430 |
| Khoá đứng | Như trên nhưng đứng, viết hoa đầu câu | 160 | y 470, dùng cho đoạn các mốc ("Nhìn lại", "Khác nhau") |
| Số chủ đề | Trắng, đứng | 230 | Bên trái cụm chủ đề, cùng dòng dẫn "chủ đề đầu tiên" và chữ khoá |
| Viên mốc | Nền trắng bo tròn, chữ navy `#1F2643` | 46, viên 200 x 94 | y 310, x 222, 540, 858 |
| "0 đến 1" | Đứng, số lime, "đến" trắng | 170 | Trên đầu, chân chữ có thể khuất sau tóc |

- Chỉ hiện chỗ cần nhấn, không sub toàn bộ lời. Dẫn và khoá đọc nối thành một câu.
- Không hộp nền sau chữ. Quầng sáng .19, bóng .095 (đậm hơn từng bị chê).
- Chữ giữ tới hết ý rồi tắt thẳng. Giữ đủ chữ, muốn thoáng thì bớt hiệu ứng chứ không bớt chữ.
- **Hai bên mặt luôn trống.** Cảnh có người thì chữ ở trên đầu, không ngang ngực.

### Vùng an toàn TikTok
- Trái phải: x 120 đến 960. Trên: Từ y 180.
- Nửa dưới khung: Rộng tối đa 620 và ở giữa (tránh cột nút), đáy chữ không quá y 1420 (tránh tên kênh, chú thích). Chỉ dùng khi ảnh phủ kín: Dẫn y 1190, khoá y 1290.

## 4. Zoom theo lời
Đo từ bản dựng tay người dùng khen: Hai cỡ, đỉnh đầu đứng yên nên chỗ của chữ không đổi.
| Kiểu trong kịch bản | Làm gì | Dùng khi |
|---|---|---|
| `vao` | Rộng 1,0 lên gần 1,2 lần trong 8 khung, tốc độ đều, đúng từ nhấn, rồi giữ hết ý | "tôi là **Thanh**", "đánh đổi", "chia sẻ" |
| `ve` | Thu về êm 9 khung | Trước khi logo AVES hoặc "0 đến 1" hiện, để chừa chỗ |
| `ve_ngay`, `vao_ngay` | Đổi cỡ bằng vết cắt | Đầu câu mới, hoặc lúc ảnh đang che |
| `chu_de` | Về rộng tức thì rồi phóng lên trong 13 khung | Đầu **mỗi** chủ đề |
| `cham` | Tiến chậm 1,2 giây | Câu kể chuyện, tối đa một lần |

- Mở clip đang ở cỡ gần, lùi ra trong 0,3 giây.
- Mỗi cú phải trả lời được "vì từ nào". Tập 1 dài 63 giây có khoảng 11 lần phóng vào, cỡ gần chiếm hơn nửa thời gian thấy người.
- Phóng xong phải giữ, không phóng rồi thu ngay. Không phóng khi đang có ảnh. Từng bị chê cả hai phía: 25 cú vụn thì giật, 2 cú thì thiếu nhấn nhá.

## 5. Liều lượng
- Mỗi lúc một thứ chuyển động. Chữ chỉ trượt vào 0,3 giây rồi đứng yên.
- Hiệu ứng đặc biệt (nút Theo dõi, ba viên mốc, logo, ảnh lật giấy) chỉ 2 đến 3 lần mỗi video. Icon 3 đến 5 lần mỗi phút.
- Không loé, không rung, không hạt bay, không chữ gõ nhanh, không khung viền, không hộp màu.
- Tự hỏi trước khi gửi: Bỏ hiệu ứng này đi thì video có kém rõ không? Không thì bỏ.

## 6. Mọi thứ là một lớp riêng trong CapCut
Người dùng sẽ tự sửa, nên không gộp:
- Mỗi chữ là chữ thật, gõ sửa được. Dòng dẫn, chữ khoá, số chủ đề, dòng series, "TẬP N" tách nhau.
- Mỗi ảnh, icon, logo, nút Theo dõi là một clip riêng. Hai ảnh trên dưới là hai clip.
- Lớp xanh một track. Góc quay khác nằm ở track trên, xoá đi là thấy lại chính diện.
- Giọng cắt đúng theo từng đoạn hình, để riêng khỏi hình. Nhạc một track. Mỗi tiếng động một mảnh riêng.
- Ngoại lệ phải nói rõ với người dùng: Bên trong clip dựng sẵn (icon, logo, ảnh chuyển động) thì dời, cắt, xoá, thu nhỏ được nhưng không sửa được nét vẽ.
- Chống giật: Ảnh chuyển động dựng sẵn thành clip; chữ tối đa 2 keyframe; mỗi đoạn hình người tối đa 4 keyframe.

## 7. Những câu đã chốt cách làm
- "Công ty công nghệ AVES": Dòng trắng ở trên, logo hiện to đúng lúc đọc tên, giữ tới câu sau, **không chèn ảnh**.
- "Theo dõi": Nút bấm, con trỏ bấm đúng lúc đọc.
- "Mốc 1, 2, 3": Ba viên trắng hiện lần lượt theo lời, rồi chữ khoá đứng.
- Tên thương hiệu trong video viết đúng "AVES".
