from flask import current_app
from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField, FileRequired
from wtforms import (
    DateField,
    PasswordField,
    SelectField,
    StringField,
    TextAreaField,
    TimeField,
)
from wtforms.validators import DataRequired, EqualTo, Length, Optional, ValidationError

from .models import THU_LABELS
from .utils import is_phone

BAT_BUOC = "Vui lòng điền mục này."


def Required():
    return DataRequired(BAT_BUOC)


def _min_password(form, field):
    n = current_app.config["MIN_PASSWORD_LENGTH"]
    if len(field.data or "") < n:
        raise ValidationError(f"Mật khẩu tối thiểu {n} ký tự.")


def _phone(form, field):
    if not is_phone(field.data):
        raise ValidationError("Số điện thoại không hợp lệ (10 số, bắt đầu bằng 0).")


# ---------- Đăng nhập, đăng ký ----------

class LoginForm(FlaskForm):
    identifier = StringField("Mã TN hoặc số điện thoại phụ huynh", validators=[Required()])
    password = PasswordField("Mật khẩu", validators=[Required()])


class RegisterForm(FlaskForm):
    ma_tn = StringField("Mã thiếu nhi (mã TN)", validators=[Required(), Length(max=20, message="Tối đa 20 ký tự.")])
    sdt = StringField("Số điện thoại phụ huynh", validators=[Required(), _phone])
    password = PasswordField("Mật khẩu", validators=[Required(), _min_password])
    password2 = PasswordField(
        "Nhập lại mật khẩu",
        validators=[Required(), EqualTo("password", "Hai mật khẩu không khớp.")],
    )


# ---------- Quản trị ----------

class TinTucForm(FlaskForm):
    tieu_de = StringField("Tiêu đề", validators=[Required(), Length(max=200, message="Tối đa 200 ký tự.")])
    loai = SelectField("Loại", choices=[("tin_tuc", "Tin tức"), ("thong_bao", "Thông báo")])
    ngay_dang = DateField("Ngày đăng", validators=[Required()])
    noi_dung = TextAreaField("Nội dung", validators=[Required()])


class GioLeThuongForm(FlaskForm):
    thu = SelectField("Thứ", coerce=int, choices=list(enumerate(THU_LABELS)))
    gio = TimeField("Giờ", validators=[Required()])
    ghi_chu = StringField("Ghi chú", validators=[Optional(), Length(max=200, message="Tối đa 200 ký tự.")])


class LeTrongForm(FlaskForm):
    ten_le = StringField("Tên lễ", validators=[Required(), Length(max=200, message="Tối đa 200 ký tự.")])
    ngay = DateField("Ngày", validators=[Required()])
    gio = TimeField("Giờ", validators=[Required()])
    ghi_chu = StringField("Ghi chú", validators=[Optional(), Length(max=200, message="Tối đa 200 ký tự.")])


class LoiChuaForm(FlaskForm):
    ngay = DateField("Ngày", validators=[Required()])
    trich_dan = StringField("Trích dẫn (ví dụ: Mt 5,1-12)", validators=[Optional(), Length(max=100, message="Tối đa 100 ký tự.")])
    noi_dung = TextAreaField("Nội dung (phần trích)", validators=[Required()])
    nguon = StringField("Nguồn", validators=[Optional(), Length(max=200, message="Tối đa 200 ký tự.")])


class LichThieuNhiForm(FlaskForm):
    ngay = DateField("Ngày", validators=[Required()])
    noi_dung = TextAreaField("Nội dung", validators=[Required()])


class HinhAnhForm(FlaskForm):
    file = FileField(
        "Ảnh (jpg, png, webp; tối đa 5 MB)",
        validators=[FileRequired("Chưa chọn ảnh."), FileAllowed(["jpg", "jpeg", "png", "webp"], "Chỉ nhận ảnh jpg, png, webp.")],
    )
    chu_thich = StringField("Chú thích", validators=[Optional(), Length(max=300, message="Tối đa 300 ký tự.")])
    ngay_dang = DateField("Ngày đăng", validators=[Required()])


class HinhAnhEditForm(FlaskForm):
    chu_thich = StringField("Chú thích", validators=[Optional(), Length(max=300, message="Tối đa 300 ký tự.")])
    ngay_dang = DateField("Ngày đăng", validators=[Required()])


class EmptyForm(FlaskForm):
    """Form rỗng, chỉ để có CSRF token cho các nút xóa, đăng xuất."""
