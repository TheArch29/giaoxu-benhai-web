import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    # Mặc định chỉ dùng khi chạy thử trên máy. Khi chạy thật phải đặt SECRET_KEY trong .env.
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-chi-dung-tren-may"

    SQLALCHEMY_DATABASE_URI = (
        os.environ.get("DATABASE_URL")
        or f"sqlite:///{BASE_DIR / 'instance' / 'giaoxu.db'}"
    )
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    # Ảnh upload
    UPLOAD_FOLDER = BASE_DIR / "app" / "static" / "uploads"
    ALLOWED_IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB mỗi lần gửi form

    # Giờ Việt Nam, dùng để xác định "hôm nay" (máy chủ thường chạy giờ UTC)
    TIMEZONE = "Asia/Ho_Chi_Minh"

    # Mỗi số điện thoại phụ huynh tạo tối đa bao nhiêu tài khoản
    MAX_ACCOUNTS_PER_PHONE = 3
    MIN_PASSWORD_LENGTH = 8

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"


class ProductionConfig(Config):
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = "test"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
