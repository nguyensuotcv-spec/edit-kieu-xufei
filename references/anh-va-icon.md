# Ảnh AVES và icon minh hoạ

Nên có minh hoạ, nhưng không lạm dụng: Người xem đến để nghe anh Thanh. Ảnh che dưới 40% thời lượng.

## 1. Tìm ảnh, theo thứ tự
1. **Kho ảnh có sẵn**: `~/TinChuan_1412/aves/kho-anh` (đổi chỗ bằng biến môi trường `AVES_ANH`). Người dùng sẽ bỏ thêm ảnh đẹp vào đây. Mỗi lần dựng chạy `kho_anh.py quet` để nhận ảnh mới, rồi `kho_anh.py tim <từ>`.
2. **Website** https://aves.tech.
3. **Page Facebook** https://www.facebook.com/avesofficial. Quét mục Ảnh và Bài viết để thấy ảnh mới. Chưa đăng nhập thì chỉ hiện khoảng 8 ảnh gần nhất ở cỡ nhỏ, muốn xem hết người dùng phải tự đăng nhập trong trình duyệt. Nhiều ảnh trên Page có chữ thiết kế sẵn, tránh dùng làm nền.
4. Vẫn thiếu: Nói rõ cần ảnh gì, chụp thế nào. Không lấy ảnh hãng khác thay.

Luôn tìm thêm ảnh mới, không dùng mãi vài tấm cũ: Ảnh đã dùng ghi tên tập vào `da_dung` trong `danh-muc.json`. Hỏi trước khi tải ảnh từ web về, nói rõ ảnh nào, từ đâu. Ảnh mới bỏ vào `moi-them/`, xem rồi xếp vào thư mục đúng chủ đề.

## 2. Chọn ảnh
- Đúng nghĩa câu đang nói. Ưu tiên người thật, tay đang làm, xưởng thật; ít dùng ảnh dựng 3D.
- **Nhìn tận mắt**: Không xe, logo hãng khác. Không cắt đầu người. Không ảnh mờ.
- Cột `hop`: "kín màn" thì phủ kín được; "nửa màn" thì xếp trên hoặc dưới; "chỉ dùng nhỏ" thì tránh.
- Ảnh AVES không ghi nguồn. Ảnh báo ghi "Nguồn ảnh: Tổng hợp".

## 3. Đặt ảnh
- Vào đúng từ được nhắc. Giữ khoảng 3 giây, tối thiểu 2,5. Mỗi đoạn 1 đến 2 tấm.
- Kín màn (`kin`), hoặc hai ảnh ngang xếp trên và dưới (`tren`, `duoi`), tấm sau vào chậm 0,4 đến 0,5 giây.
- Trong ảnh có chữ thì dẫn y 1190, khoá y 1290. Hết ảnh về mặt anh Thanh, để yên một nhịp.
- Không đặt ảnh sát đoạn đổi góc.

## 4. Icon cạnh chữ (học từ Xu Fei)
Xu Fei đặt icon nhỏ cạnh chữ khoá: Chìa khoá, túi, con mắt. Icon vào lệch chữ 1 đến 3 khung, giúp hiểu nghĩa nhanh hơn chứ không để trang trí.
- Chỉ dùng bộ `scripts/icon.py` (27 icon nét, tự vẽ, không vướng bản quyền): `icon.py bang xem.png`.
- Icon trắng cạnh chữ lime, cao bằng chữ. Mỗi chữ một icon, đặt trước chữ.
- Chỉ thêm khi từ có hình rõ ràng. Không lặp icon trong một video. 3 đến 5 icon mỗi phút.

| Từ | Icon |
|---|---|
| Con người, đội ngũ, gặp nhau | `con_nguoi`, `doi_ngu`, `gan_ket` |
| Cột mốc, mục tiêu, thời gian, hoàn thành | `cot_moc`, `muc_tieu`, `thoi_gian`, `hoan_thanh` |
| Quyết định, đánh đổi, nhìn lại, chìa khoá | `quyet_dinh`, `danh_doi`, `nhin_lai`, `chia_khoa` |
| Ý tưởng, khởi nghiệp, tăng trưởng, chia sẻ | `y_tuong`, `khoi_nghiep`, `tang_truong`, `chia_se` |
| Xe điện, pin, năng lượng, mặt trời, xanh | `xe_dien`, `pin`, `nang_luong`, `mat_troi`, `xanh` |
| Công nghệ, kết nối, sản phẩm, xưởng, kỹ thuật | `cong_nghe`, `ket_noi`, `san_pham`, `nha_may`, `ky_thuat` |
| Địa điểm, video | `dia_diem`, `video` |

Thiếu icon thì vẽ thêm vào `icon.py` cùng nét dày 9 trên khung 100.
