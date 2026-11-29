# Hệ thống giao diện

Được thiết kế với sự hỗ trợ của skill [ui-ux-pro-max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), sau đó chọn lọc lại cho đúng với website giáo xứ. Mọi màu và khoảng cách đều khai báo bằng biến CSS ở đầu file `app/static/css/style.css`.

## Đối tượng và nguyên tắc
- **Người dùng:** giáo dân (nhiều người lớn tuổi), phụ huynh, các em thiếu nhi. Phần lớn xem trên điện thoại.
- **Phong cách:** "Accessible & Ethical": chữ thân bài 18px, tương phản tối thiểu 4.5:1, vùng bấm tối thiểu 44px, viền focus rõ ràng, tôn trọng `prefers-reduced-motion`.
- **Không JavaScript:** menu điện thoại dùng `<details>`, xác nhận xóa dùng trang riêng, đổi tháng và năm học dùng link hoặc form GET.

## Chỗ đã điều chỉnh so với gợi ý của skill
| Skill gợi ý | Đã chọn | Lý do |
|---|---|---|
| Bố cục Hero + Testimonials + CTA | Bảng "Hôm nay" + ô truy cập nhanh | Đây là cổng thông tin, không phải trang bán hàng. Carousel cần JavaScript |
| Màu chủ đạo tím #7C3AED | Xanh Đức Mẹ #1E3A6E | Tím là màu phụng vụ Mùa Vọng và Mùa Chay, dùng quanh năm không hợp |
| Màu nhấn vàng #A16207 | Giữ nguyên, thêm #854D0E cho chữ nhỏ | #A16207 trên nền vàng nhạt chưa đạt 4.5:1 |
| Chữ Cormorant Garamond / Crimson Pro / Cinzel | Lora (tiêu đề, Lời Chúa) + Be Vietnam Pro (thân bài) | Cinzel không có dấu tiếng Việt. Chữ có serif cỡ nhỏ khó đọc trên điện thoại |
| Nạp font từ Google Fonts | Font tự host trong `static/fonts` | Tải nhanh hơn, không phụ thuộc dịch vụ ngoài |

## Màu (chế độ sáng / tối)
| Token | Sáng | Tối | Dùng cho |
|---|---|---|---|
| `--bg` | #FBF8F3 | #14171C | Nền trang (giấy ngà) |
| `--surface` | #FFFFFF | #1C2128 | Thẻ, header |
| `--text` | #1F1A14 | #EDE8E0 | Chữ chính |
| `--muted` | #5B5247 | #B5AC9F | Chữ phụ |
| `--primary` | #1E3A6E | #9DB7E8 | Nút, link, bảng "Hôm nay" |
| `--accent` | #A16207 | #E0B252 | Icon, đường viền Lời Chúa |
| `--accent-text` | #854D0E | #E0B252 | Chữ nhỏ trên nền vàng nhạt |

## Thành phần chính
- **Bảng "Hôm nay"** (trang chủ): ngày, thánh lễ kế tiếp (tính theo giờ Việt Nam), các giờ lễ trong ngày. Giờ đã qua được gạch ngang.
- **Ô truy cập nhanh:** 6 ô lớn có icon, dành cho người ít dùng menu.
- **Chip giờ lễ:** `.chip`. Lễ trọng dùng `.chip-gold`.
- **Ô ngày:** macro `date_block`, dùng cho lịch thiếu nhi và lễ trọng.
- **Ô nhập:** macro `field(f, hint=...)`. Lỗi hiện ngay dưới ô và gắn `aria-describedby`.
- **Icon:** Lucide, SVG inline qua macro `icon(name, size)` trong `templates/_icons.html`. Không dùng emoji làm icon.

## Kiểm tra trước khi giao
- Không tràn ngang ở các độ rộng 390, 768, 1100, 1200, 1280, 1440px.
- axe-core (WCAG 2 A/AA): không còn lỗi trên các trang công khai ở cả 2 chế độ sáng/tối, và trên các trang admin.
