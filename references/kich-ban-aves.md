# Kịch bản cho aves.py

Mọi giờ tính bằng giây trên video đã cắt. Đường dẫn tính từ chỗ đặt file JSON. Mẫu đủ mục: `assets/mau/kich-ban-aves.json`.

| Khoá | Nội dung |
|---|---|
| `tap` | "Tập 2" (tự in hoa). `series` chỉ ghi khi muốn đổi câu |
| `doan` | Các đoạn chính diện nối nhau: `file`, `tu` (giây trong clip gốc), `dai` |
| `giong` | Clip gốc nào dùng giọng đã lọc nào: `{"goc1.mov": "goc1_sach.wav"}`. Tên phải viết y như trong `doan` |
| `goc_khac` | Góc quay khác: `t`, `den`, `file`, `tu`. Tự nằm trên chính diện, không tiếng |
| `zoom` | `[giây, kiểu]`, kiểu: `vao`, `ve`, `vao_ngay`, `ve_ngay`, `chu_de`, `cham`. Phải xen kẽ vào rồi về, sai thì báo |
| `chu` | `t`, `den` và một trong hai: `dan` hoặc `khoa`. Thêm: `icon`, `dung` (chữ đứng), `px`, `y`, `tieng` (tên khác, hoặc "" để im) |
| `chu_de` | `t`, `den`, `so`, `dan`, `khoa`: `[["CON NGƯỜI", giây đọc]]`, tối đa 2 dòng |
| `vien` | `t`, `den`, `chu`, `x` |
| `ten_series` | `moc`: giây đọc từng từ "0", "đến", "1"; `den`; `sau_dau` (chỉ khi hình ở cỡ rộng) |
| `logo` | `t` là lúc đọc tên AVES; `den`; `y`, `rong` nếu đổi |
| `theo_doi` | `t` là lúc đọc "theo dõi"; `den` |
| `anh` | `t`, `den`, `file`, `o` (`kin`, `tren`, `duoi`), `tam` [x, y] từ 0 đến 1 |
| `tieng` | Tiếng thêm tay: `t`, `ten`, `bac` |
| `nhac` | File nhạc. `nhac_duoi_giong` mặc định 23 dB |
| `ket` | Dài đoạn kết, mặc định 2,6. Đặt 0 để bỏ |
| `neo`, `dau` | Đỉnh đầu [x, y] và khoảng y của đầu [trên, dưới] khi khung quay khác Tập 1 |

`kiem` báo **LỖI** (sát mép, TikTok che, chữ đè, che mặt, giật: Phải sửa, còn lỗi thì không ghi) và **NHẮC** (ảnh quá nhanh, đổi góc quá nhiều, chưa lọc ồn: Cân nhắc).

Lấy giờ từng chữ: `swiftc -O stt.swift -o stt && ./stt giong.wav loi.json` (cần macOS 26). Giờ máy nhận lệch tới 0,25 giây, nên từ nhấn phải dò lại trên sóng giọng, lệch quá 0,03 giây thì sửa.
