# giaoxu-benhai-web

Website Giáo xứ Bến Hải. Mục tiêu: giáo dân dễ dàng nắm bắt thông tin của giáo xứ.

Công nghệ: Python Flask + Jinja (HTML) + CSS, **không dùng JavaScript**. Database chạy trên máy là SQLite, khi deploy có thể chuyển sang MySQL bằng biến `DATABASE_URL`.

## Chạy trên máy (Windows)

Cần Python 3.11 trở lên. Mở **PowerShell** trong thư mục repo:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
flask init-db
flask seed-gio-le
flask create-admin
flask run
```

Mở trình duyệt vào http://127.0.0.1:5000. Trang quản trị ở `/admin`, đăng nhập bằng tài khoản vừa tạo với `flask create-admin`.

Trên macOS hoặc Linux, thay `.venv\Scripts\activate` bằng `source .venv/bin/activate`.

Chạy test: `pytest`

## Xem thử qua link online tạm (Windows)

Chạy web trên máy và tạo link `https://....trycloudflare.com` để người khác mở được. Trong PowerShell, đứng ở thư mục dự án:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\xem-online.ps1
```

Script tự cài cloudflared (qua winget), tạo `.venv`, cài thư viện, tạo database, nạp giờ lễ, hỏi tạo admin nếu chưa có, chạy web với **debug tắt** và `SECRET_KEY` ngẫu nhiên, rồi in ra link. Bấm Ctrl+C để dừng.

Chỉ dùng để xem thử: link đổi mỗi lần chạy, tắt máy là mất. Không nhập dữ liệu thật của thiếu nhi khi đang mở link công khai.

## Lệnh quản lý

| Lệnh | Việc |
|---|---|
| `flask init-db` | Tạo các bảng còn thiếu (không xóa dữ liệu cũ) |
| `flask seed-gio-le` | Nạp giờ lễ thường theo bản kế hoạch, chỉ chạy khi bảng đang trống |
| `flask create-admin` | Tạo tài khoản admin duy nhất |

## Cấu trúc

```
app/
  __init__.py        tạo app, đăng ký trang, các lệnh flask
  config.py          cấu hình (SECRET_KEY, DATABASE_URL, giờ Việt Nam...)
  models.py          11 bảng database
  scoring.py         công thức điểm (chuyên cần, TB kiểm tra, TB học kỳ, TB năm)
  forms.py           các form nhập liệu
  blueprints/
    public.py        /, /thong-tin, /gio-le, /loi-chua, /tin-tuc, /hinh-anh, /lien-he
    thieu_nhi.py     /thieu-nhi/lich (công khai), /thieu-nhi/thong-tin (cần đăng nhập)
    auth.py          /login, /register, /chon-tai-khoan, /logout
    admin.py         /admin (chỉ admin)
  templates/         giao diện HTML
  static/css/        giao diện (xem docs/DESIGN.md)
  static/fonts/      font tự host: Lora, Be Vietnam Pro (OFL)
tests/               test tự động (pytest)
```

## Quy tắc quan trọng

- **Đăng ký:** mã TN + SĐT phụ huynh + mật khẩu. SĐT phải khớp với SĐT Ban học tập đã lưu trong bảng `thieu_nhi`. Mỗi mã TN chỉ có 1 tài khoản, mỗi SĐT tối đa 3 tài khoản.
- **Đăng nhập bằng SĐT:** nếu mật khẩu khớp nhiều em thì hiện danh sách để chọn.
- **Thiếu nhi, điểm, điểm danh:** chỉ hiển thị. Dữ liệu được đồng bộ từ nền tảng quản lý lớp (làm sau), website không có chức năng sửa.
- **"Hôm nay"** tính theo giờ Việt Nam, không theo giờ máy chủ.
- **Không tự bịa nội dung:** trang Thông tin và Liên hệ đang để "đang cập nhật", chờ nội dung thật từ giáo xứ.

## Việc còn mở

- Nguồn Lời Chúa hằng ngày và điều khoản bản quyền của nguồn đó.
- Cách đưa dữ liệu thiếu nhi, điểm, điểm danh vào (nhập từ Excel hoặc đồng bộ).
- Hosting: Vercel không giữ được file SQLite và ảnh upload. Nếu deploy lên Vercel thì cần MySQL thuê ngoài và nơi lưu ảnh riêng.
- Giới hạn số lần đăng nhập sai (chống dò mật khẩu).
