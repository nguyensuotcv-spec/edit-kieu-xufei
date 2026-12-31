# edit-kieu-xufei

Skill cho Claude Code: Dựng video dọc 9:16 kiểu người ngồi nói cho kênh của AVES. Cách dựng học từ 11 video của kênh TikTok @xufei.xiaomi, chỉnh theo nhận diện AVES và các góp ý đã duyệt.

## Cài
```bash
git clone git@github.com:nguyensuotcv-spec/edit-kieu-xufei.git ~/.claude/skills/edit-kieu-xufei
pip3 install numpy Pillow
```
Mở Claude Code và nói: "Dựng tập mới cho anh Thanh, clip nằm trong dự án CapCut ...".

## Cần có
macOS 13 trở lên (lấy giờ từng chữ cần macOS 26), Python 3.9 trở lên, Xcode Command Line Tools, CapCut bản máy tính.

## Bên trong
| Chỗ | Nội dung |
|---|---|
| `SKILL.md` | Điểm bắt đầu: Bất biến, quy trình, công cụ |
| `references/quy-tac-aves.md` | Quy tắc đã duyệt cho AVES |
| `references/dung-tho.md` | Lọc ồn, chọn và khớp góc quay |
| `references/chuyen-dong.md`, `am-thanh.md`, `anh-va-icon.md` | Bộ chuyển động, bộ tiếng, ảnh và icon |
| `references/11-video/` và các file còn lại | Phần học từ Xu Fei |
| `scripts/aves.py` | Bộ dựng: Điền kịch bản JSON, ra dự án CapCut mỗi thứ một lớp |
| `scripts/do_tho.py`, `kho_anh.py`, `icon.py` | Dựng thô, kho ảnh, icon |
| `assets/` | Font, logo, bộ tiếng tự tổng hợp, kịch bản mẫu |

Ảnh AVES không nằm trong kho này. Đặt ở máy và trỏ bằng biến môi trường `AVES_ANH`.

## Bản quyền
- Không chứa video, nhạc hay âm thanh của Xu Fei, Xiaomi. Bảng đo là ghi chép quan sát.
- Tiếng động do `scripts/tieng.py` tự tổng hợp, icon do `scripts/icon.py` tự vẽ.
- Font Be Vietnam Pro và Montserrat theo giấy phép SIL Open Font License.
- Logo trong `assets/thuong-hieu/` và quy tắc nhận diện thuộc AVES. **Để kho ở chế độ riêng tư.**
