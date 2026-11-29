"""11 bảng theo mục 7 của bản kế hoạch.

Bảng thieu_nhi, diem, diem_danh chỉ để HIỂN THỊ: dữ liệu được đồng bộ từ nền tảng
quản lý lớp (làm sau), website này không có chức năng sửa các bảng đó.
"""
from datetime import date, datetime, time, timezone

from flask_login import UserMixin
from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db

THU_LABELS = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ nhật"]


class Lop(db.Model):
    __tablename__ = "lop"
    id: Mapped[int] = mapped_column(primary_key=True)
    ten_lop: Mapped[str] = mapped_column(String(50), unique=True)

    thieu_nhi: Mapped[list["ThieuNhi"]] = relationship(back_populates="lop")


class ThieuNhi(db.Model):
    __tablename__ = "thieu_nhi"
    ma_tn: Mapped[str] = mapped_column(String(20), primary_key=True)
    ten_thanh: Mapped[str | None] = mapped_column(String(50))
    ho_ten: Mapped[str] = mapped_column(String(100))
    lop_id: Mapped[int | None] = mapped_column(ForeignKey("lop.id"))
    # SĐT phụ huynh do Ban học tập cung cấp. Khi đăng ký, SĐT nhập vào phải khớp
    # với số này để người lạ biết mã TN cũng không chiếm được tài khoản của em.
    sdt_phu_huynh: Mapped[str | None] = mapped_column(String(15), index=True)

    lop: Mapped[Lop | None] = relationship(back_populates="thieu_nhi")


class User(UserMixin, db.Model):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    # Tài khoản thiếu nhi: mỗi mã TN chỉ có một tài khoản (unique)
    ma_tn: Mapped[str | None] = mapped_column(ForeignKey("thieu_nhi.ma_tn"), unique=True)
    sdt: Mapped[str | None] = mapped_column(String(15), index=True)
    # Chỉ tài khoản admin có tên đăng nhập
    username: Mapped[str | None] = mapped_column(String(50), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(10), default="user")  # "admin" | "user"
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))

    thieu_nhi: Mapped[ThieuNhi | None] = relationship()

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"


class Diem(db.Model):
    __tablename__ = "diem"
    __table_args__ = (UniqueConstraint("ma_tn", "nam_hoc", "hoc_ky"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    ma_tn: Mapped[str] = mapped_column(ForeignKey("thieu_nhi.ma_tn"), index=True)
    nam_hoc: Mapped[str] = mapped_column(String(9))  # ví dụ "2026-2027"
    hoc_ky: Mapped[int]  # 1 hoặc 2
    diem_15p: Mapped[float | None]
    diem_1_tiet: Mapped[float | None]
    diem_cuoi_ky: Mapped[float | None]


class DiemDanh(db.Model):
    __tablename__ = "diem_danh"
    __table_args__ = (UniqueConstraint("ma_tn", "ngay"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    ma_tn: Mapped[str] = mapped_column(ForeignKey("thieu_nhi.ma_tn"), index=True)
    nam_hoc: Mapped[str] = mapped_column(String(9))
    hoc_ky: Mapped[int]
    ngay: Mapped[date]
    co_mat: Mapped[bool]


class LichThieuNhi(db.Model):
    __tablename__ = "lich_thieu_nhi"
    id: Mapped[int] = mapped_column(primary_key=True)
    ngay: Mapped[date] = mapped_column(index=True)  # tháng lấy từ cột ngày
    noi_dung: Mapped[str] = mapped_column(Text)


class GioLeThuong(db.Model):
    __tablename__ = "gio_le_thuong"
    id: Mapped[int] = mapped_column(primary_key=True)
    thu: Mapped[int]  # 0 = Thứ 2 ... 6 = Chủ nhật (giống date.weekday())
    gio: Mapped[time]
    ghi_chu: Mapped[str | None] = mapped_column(String(200))

    @property
    def thu_label(self) -> str:
        return THU_LABELS[self.thu]


class LeTrong(db.Model):
    __tablename__ = "le_trong"
    id: Mapped[int] = mapped_column(primary_key=True)
    ten_le: Mapped[str] = mapped_column(String(200))
    ngay: Mapped[date] = mapped_column(index=True)
    gio: Mapped[time]
    ghi_chu: Mapped[str | None] = mapped_column(String(200))


class LoiChua(db.Model):
    __tablename__ = "loi_chua"
    id: Mapped[int] = mapped_column(primary_key=True)
    ngay: Mapped[date] = mapped_column(unique=True)
    trich_dan: Mapped[str | None] = mapped_column(String(100))  # ví dụ "Mt 5,1-12"
    noi_dung: Mapped[str] = mapped_column(Text)
    nguon: Mapped[str | None] = mapped_column(String(200))  # ghi nguồn để tôn trọng bản quyền


class TinTuc(db.Model):
    __tablename__ = "tin_tuc"
    id: Mapped[int] = mapped_column(primary_key=True)
    tieu_de: Mapped[str] = mapped_column(String(200))
    noi_dung: Mapped[str] = mapped_column(Text)
    ngay_dang: Mapped[date] = mapped_column(index=True)
    loai: Mapped[str] = mapped_column(String(20), default="tin_tuc")  # "tin_tuc" | "thong_bao"


class HinhAnh(db.Model):
    __tablename__ = "hinh_anh"
    id: Mapped[int] = mapped_column(primary_key=True)
    duong_dan: Mapped[str] = mapped_column(String(255))  # tên file trong static/uploads
    chu_thich: Mapped[str | None] = mapped_column(String(300))
    ngay_dang: Mapped[date] = mapped_column(index=True)
