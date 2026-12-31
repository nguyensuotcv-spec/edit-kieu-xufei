---
name: edit-kieu-xufei
description: Dựng video dọc 9:16 kiểu người ngồi nói cho anh Thanh, AVES (series "Hành trình từ 0 đến 1"), theo cách edit học từ kênh TikTok @xufei.xiaomi và các quy tắc người dùng đã duyệt. Gồm dựng thô (lọc ồn chỉ giữ giọng, chọn và khớp góc quay), chữ khoá, icon, ảnh AVES, zoom theo lời, bộ chuyển động, bộ sound effect, nhạc nền, vùng an toàn TikTok, và công cụ ghi vào CapCut với mỗi thứ một lớp riêng để sửa. Dùng khi người dùng nói dựng clip hoặc tập mới cho anh Thanh, series "0 đến 1", "kiểu Xu Fei", "kiểu Xufei", "kiểu Xiaomi", lọc ồn hay dựng thô clip người nói, đổi góc quay, hoặc hỏi về chữ, sound effect, nhạc, zoom, trám ảnh theo kiểu này, kể cả khi chỉ nói "dựng cho chuyên nghiệp hơn" với clip người ngồi nói. Bản tin Tin chuẩn thì dùng dung-ban-tin-tong-hop-capcut.
---

# Dựng clip anh Thanh, AVES theo kiểu Xu Fei

Đích đến: Nhìn chuyên nghiệp như Xu Fei nhưng **sạch**. Mỗi lúc chỉ một thứ nổi, và thứ đó rơi đúng vào từ đáng nhớ trong lời. Sang là do đúng chỗ, không phải do nhiều hiệu ứng.

## Đọc gì
| File | Đọc khi |
|---|---|
| `references/dung-tho.md` | **Luôn, đầu tiên**: Tiếng sạch, hình đúng góc |
| `references/quy-tac-aves.md` | **Luôn**: Quy tắc đã duyệt, đè lên mọi file khác |
| `references/chuyen-dong.md` | **Luôn**: Bộ chuyển động được dùng |
| `references/kich-ban-aves.md` | Khi viết kịch bản cho `aves.py` |
| `references/anh-va-icon.md` | Khi chọn ảnh, icon |
| `references/am-thanh.md` | Khi làm tiếng động, nhạc |
| `references/cham-diem.md` | Trước khi gửi bất cứ bản nào |
| `references/tu-duy.md` | Khi lập bảng từng câu: Vì sao đặt mỗi hiệu ứng |
| `references/chu.md`, `tram-canh.md`, `may-va-chuyen-canh.md`, `quay-va-kich-ban.md` | Cần kỹ thuật gốc của Xu Fei, thêm kiểu mới, hoặc hướng dẫn quay |
| `references/11-video/` | Cần ví dụ thật từng giây, tìm bằng 6 số cuối của mã video |

## Bất biến, video nào cũng có
1. Dựng thô làm trước: Chỉ còn giọng anh Thanh, chính diện là chính, đổi góc 3 đến 4 lần mỗi 2 phút.
2. Lớp nền xanh AVES chuyển êm phủ suốt video.
3. Dòng "Series hành trình từ 0 đến 1 cùng AVES" và "TẬP N" ở góc trái trên.
4. Bộ sound effect, bộ chuyển động, cách zoom hai cỡ đã duyệt.
5. Mỗi thứ xuất hiện là một thành phần riêng trong CapCut để người dùng sửa.
6. Luôn tìm thêm ảnh AVES: Kho ảnh có sẵn, aves.tech, facebook.com/avesofficial.
7. Nhạc nhẹ, tươi, miễn phí bản quyền.

## Quy trình
1. **Dựng thô** theo `dung-tho.md`: Soát kho phương tiện, lọc ồn, bỏ câu vấp, chọn chỗ đổi góc. Gửi người dùng xem.
2. **Lấy giờ từng chữ** trên giọng đã cắt, dò lại từ nhấn trên sóng âm.
3. **Lập bảng từng câu**: Từ đắt, chữ, ảnh, icon, zoom, tiếng, và vì sao. Câu thường thì ghi "để yên". Bỏ qua bước này là hiệu ứng rải đều tay, không chỗ nào nổi.
4. **Tìm ảnh** cho những câu cần chứng minh, chạy `kho_anh.py quet` trước.
5. **Viết kịch bản JSON**, chạy `kiem`, xem bảng khung, sửa.
6. **Xuất bản xem**, tự soát theo `cham-diem.md`, gửi người dùng.
7. **Ghi CapCut** trên dự án mới nhân bản. CapCut phải tắt, nhờ người dùng tắt chứ không tự tắt.
8. Nói rõ phần chưa chắc: Chưa nghe bằng tai, chưa xem trong CapCut thật.

```bash
D=~/.claude/skills/edit-kieu-xufei/scripts
python3 $D/do_tho.py                                   # dựng thô: nguon, tieng, loc, khop, goc
python3 $D/kho_anh.py quet                             # nhận ảnh AVES mới
python3 $D/icon.py bang icon.png                       # xem bộ icon
python3 $D/aves.py kiem kb.json                        # soát lỗi
python3 $D/aves.py anh  kb.json bang.png               # bảng khung
python3 $D/aves.py xem  kb.json xem.mp4                # video xem thử có tiếng
python3 $D/nhan_ban.py "<dự án gốc>" "<tên mới>"       # nhân bản dự án CapCut
python3 $D/aves.py ghi  kb.json "<thư mục dự án mới>"  # ghi thật
```
Video kiểu Xu Fei không phải của AVES: Dùng `xf.py` với `references/kich-ban-json.md`.

## An toàn
- Không ghi đè dự án cũ. Hỏi trước khi tải file, trước khi đăng hay đẩy lên mạng.
- Học cách làm, không chép: Không dùng nhạc, tiếng, logo, cảnh quay của Xu Fei hay Xiaomi.
- Bản đồ Việt Nam luôn có Hoàng Sa, Trường Sa kèm tên.
- Tên tiếng động là suy từ sóng âm, người dùng mới nghe xác nhận "xoẹt giấy".
