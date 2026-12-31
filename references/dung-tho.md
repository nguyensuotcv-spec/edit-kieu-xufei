# Dựng thô: Luôn làm đầu tiên, trước chữ, ảnh, hiệu ứng, nhạc

Người dùng chốt ngày 31/12/2026. Mục tiêu là video thật sạch: Tiếng chỉ còn giọng anh Thanh, hình đúng góc, đúng lời. Nguồn chưa sạch thì hiệu ứng nào đắp lên cũng không cứu được.

```bash
T=~/.claude/skills/edit-kieu-xufei/scripts/do_tho.py
python3 $T nguon "<thư mục dự án CapCut>" --ra bang_nguon.jpg   # mọi clip trong kho phương tiện, kể cả clip chưa kéo xuống timeline
python3 $T tieng clip.mov                                       # ồn nền, ù điện, vỡ tiếng, tiếng lạ ở giây nào
python3 $T loc   clip.mov giong_sach.wav --nghe nghe.html       # chỉ giữ giọng, giữ nguyên giờ, có trang nghe trước và sau
python3 $T khop  chinh_dien.mov goc_khac.mov                    # hai máy quay cùng lúc không, lệch mấy giây
python3 $T goc   giong_da_cat.wav --tranh 11.2-14.1,18-21       # gợi ý chỗ đổi góc, tránh các đoạn đang có ảnh
```

## 1. Tiếng
1. Chạy `tieng` cho từng clip, rồi `loc`. Lọc trên clip gốc, trước khi cắt và trước khi trộn nhạc.
2. Soát lại từng khoảng lặng và từng "tiếng lạ" máy báo. Bỏ câu nói vấp, nói lại: Lấy lần nói trọn cuối cùng.
3. Đọc kết quả: Khoảng lặng nên xuống dưới −70 dB, giọng giảm không quá 2 dB, không có dòng "giọng bị nuốt", độ sáng "giữ được". Giọng đục thì lọc lại với `--muc 80`.
4. Máy không nghe được như tai người. Ho, đằng hắng, ghế kêu trùng lúc đang nói có thể lọt: Gửi trang nghe cho người dùng và nói rõ điều này.
- Đã đo ngày 31/12/2026 trên 3 clip gốc của Tập 1: Khoảng lặng từ khoảng −46 xuống −89 dB, giọng chỉ giảm khoảng 1 dB. Thử thêm quạt, ù điện, tiếng gõ giả thì bắt đủ và lọc sạch.
- Cần macOS 13 trở lên. Không có thì dùng "Giảm tiếng ồn" hoặc "Tách giọng nói" trong CapCut.

## 2. Hình: Chính diện là chính, góc khác chỉ để đổi không khí
- Chính diện chiếm gần hết video. Đổi góc **3 đến 4 lần cho 2 phút, mỗi lần 3 đến 4 giây**. Clip 60 giây thì khoảng 2 lần.
- Góc khác do người dùng quay và bỏ vào kho phương tiện CapCut. Chạy `nguon`, xem bảng khung để tự nhận ra góc nào là góc nào, rồi xem kỹ hình ở đúng giây định dùng.
- **Khớp lời:** Chạy `khop`. Quay cùng lúc thì lấy đúng giây đã bù lệch, miệng sẽ khớp. Không cùng lúc thì chỉ lấy đoạn không thấy rõ miệng, hoặc tìm lần nói đúng câu đó. Tiếng luôn là của máy chính diện.
- Đổi góc ở đầu câu, trở về ở cuối câu, cắt thẳng. Không đổi góc trong 12% đầu clip và 8 giây cuối, không sát đoạn ảnh, không đúng lúc đang phóng hình, không giữa một chữ khoá.
- Màu và độ sáng hai góc phải gần nhau, lệch thì chỉnh góc khác theo chính diện.
- Không có góc khác thì giữ chính diện, không bịa góc bằng cách cắt lệch khung.

## 3. Xong dựng thô mới làm tiếp
Người dùng xem bản thô (đã lọc tiếng, đã cắt, đã đổi góc) thấy ổn rồi mới lên chữ, ảnh, icon, tiếng động và nhạc. Giờ từng chữ phải lấy lại trên bản giọng đã cắt.
