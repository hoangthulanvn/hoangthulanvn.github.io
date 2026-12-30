# Website hoangthulan.vn — Hướng dẫn nhanh

## Cấu trúc thư mục
| Thư mục / file | Dùng để |
|---|---|
| `src/data/site.json` | **Thông tin chung**: tên, số điện thoại, Zalo, email, link Facebook/YouTube/TikTok, khu vực, ngân sách |
| `src/data/categories.json` | Danh sách chuyên mục |
| `src/content/bai-viet/*.md` | **Bài viết** (mỗi bài một file) |
| `src/data/ban-tin/*.json` | Bản tin sáng (tạo tự động mỗi ngày) |
| `src/assets/img/` | Ảnh dùng trên web |
| `build.py` | Tạo website từ dữ liệu trên |
| `scripts/ban_tin.py` | Lấy tin & gợi ý content mỗi sáng |
| `.github/workflows/deploy.yml` | Lịch tự động trên GitHub (6h sáng mỗi ngày + mỗi khi có thay đổi) |
| `public/` | Website đã build (bản xem thử trên máy) |

## Thêm bài viết mới
1. Copy một file trong `src/content/bai-viet/`, đổi tên file (tên file = đường dẫn bài, viết không dấu, nối bằng gạch ngang).
2. Sửa phần đầu file:
```
tieu_de: Tiêu đề bài
chuyen_muc: kinh-nghiem-mua   (kinh-nghiem-mua | kinh-nghiem-ban | phap-ly | tai-chinh | cai-tao-noi-that)
ngay: 2026-12-05              (để ngày tương lai = hẹn giờ đăng)
anh: can-ho-03.jpg            (ảnh trong src/assets/img)
tom_tat: Một câu tóm tắt
---
Nội dung bài viết (## là tiêu đề mục, - là gạch đầu dòng, **chữ đậm**)
```
3. Tải file lên GitHub (kéo thả trên trang github.com) → web tự cập nhật sau khoảng 1–2 phút.

## Bản tin & gợi ý content
- Bản tin công khai: `https://hoangthulan.vn/ban-tin/`
- Gợi ý video/content hằng ngày (trang nội bộ, không hiện trên Google): `https://hoangthulan.vn/ban-tin/y-tuong/`
- Muốn gợi ý content thông minh hơn: thêm khóa API Claude vào GitHub → Settings → Secrets → Actions, đặt tên `ANTHROPIC_API_KEY`.

## Form tư vấn
Mặc định khi khách bấm "Gửi thông tin", lời nhắn sẽ được chép sẵn và mở Zalo của chị.
Muốn nhận thông tin qua email: tạo form miễn phí tại formspree.io rồi dán link vào `form_endpoint` trong `site.json`.

## Xem thử trên máy
Cần Python: `pip install markdown` → `python build.py` → mở thư mục `public/`.

## Cập nhật bảng giá chung cư hằng tháng
- Số liệu nằm trong `src/data/gia-chung-cu.json`. Trường `luu_y` là dòng lưu ý hiện trên bảng giá, để trống thì ẩn. Mỗi dự án có danh sách `ban` (căn bán) và `thue` (tin thuê), mỗi dòng là `[diện tích m², số phòng ngủ, giá]` — giá bán tính bằng tỷ, giá thuê tính bằng triệu/tháng.
- Đầu mỗi tháng: sửa `thang`, `cap_nhat`, `lan_sau`, thay các dòng giá mới và sửa đoạn `nhan_xet` của từng dự án. Web tự tính giá trung vị, đơn giá, bảng theo ngân sách và lợi suất cho thuê.
- Căn đang bán, cho thuê nằm trong `src/data/can-ho.json`: `cap_nhat` là ngày cập nhật căn bán, `cap_nhat_thue` là ngày cập nhật căn thuê.
- Thêm dự án mới: copy một khối dự án, đổi `slug`, `ten`, `dia_chi`… là có trang `/gia-chung-cu/<slug>/`.

## Thanh tin cậy, nhận xét khách hàng, video
- `src/data/site.json` → `tin_cay`: 4 ô số liệu dưới đầu trang chủ, mỗi ô là `["con số", "mô tả"]`.
- `src/data/khach-hang.json`: thêm nhận xét khách (ten, mo_ta, loi). Có ít nhất 1 nhận xét thì trang chủ hiện mục "Khách hàng nói gì".
- `src/data/video.json`: thêm video YouTube (tieu_de, youtube = mã video). Có video thì trang chủ hiện mục "Video review". Điền link kênh vào `youtube` trong site.json để hiện nút "Xem kênh YouTube".
- Trang ký gửi: `/ky-gui-can-ho/`.

## Google Search Console và Google Business

- Mã xác minh Search Console (cách "Thẻ HTML"): dán phần `content="..."` vào `google_site_verification` trong `src/data/site.json`. Web tự chèn thẻ vào mọi trang.
- Sau khi hồ sơ Google Business được duyệt, dán đường link chia sẻ Google Maps của hồ sơ vào `google_maps` để Google nối web với hồ sơ.
- Sơ đồ trang để khai báo: `https://hoangthulan.vn/sitemap.xml`.

## Cẩm nang PDF mua chung cư lần đầu

- Trang tải: `/cam-nang-mua-chung-cu/` (khách nhập tên + số Zalo rồi tải). File: `src/assets/files/cam-nang-mua-chung-cu-lan-dau-hoang-lan.pdf`.
- Tạo lại PDF (ví dụ sau khi cập nhật bảng giá tháng mới): `python scripts/cam_nang_pdf.py <thư mục font>` (cần Chrome, gói `qrcode`, font Be Vietnam Pro và Lora).
- Khi chưa có `form_endpoint`, tên và số điện thoại khách chỉ đến Hoàng Lan nếu khách bấm nhắn Zalo. Có `form_endpoint` thì mọi lượt tải đều gửi thông tin về.
