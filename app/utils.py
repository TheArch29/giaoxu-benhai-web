import re
from datetime import date, datetime
from zoneinfo import ZoneInfo

from flask import current_app


def now_vn() -> datetime:
    """Thời điểm hiện tại theo giờ Việt Nam (không theo giờ máy chủ)."""
    return datetime.now(ZoneInfo(current_app.config["TIMEZONE"]))


def today() -> date:
    """Ngày hôm nay theo giờ Việt Nam."""
    return now_vn().date()


def normalize_phone(raw: str) -> str:
    """Chuẩn hóa SĐT: bỏ khoảng trắng, dấu chấm, gạch; +84/84 -> 0.

    '+84 912.345.678' -> '0912345678'
    """
    digits = re.sub(r"\D", "", raw or "")
    if digits.startswith("84") and len(digits) == 11:
        digits = "0" + digits[2:]
    return digits


def is_phone(raw: str) -> bool:
    return bool(re.fullmatch(r"0\d{9}", normalize_phone(raw)))


def fmt_diem(value: float | None) -> str:
    """Hiển thị điểm 2 chữ số thập phân, hoặc 'Chưa có'."""
    return "Chưa có" if value is None else f"{value:.2f}"
