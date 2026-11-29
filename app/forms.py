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


def _min_password(form, field):
    n = current_app.config["MIN_PASSWORD_LENGTH"]
    if len(field.data or "") < n:
        raise ValidationError(f"Mật khẩu tối thiểu {n} ký tự.")


def _phone(form, field):
    if not is_phone(field.data):
        raise ValidationError("Số điện thoại không hợp lệ (10 số, bắt đầu bằng 0).")


# ---------- Đăng nhập, đăng ký ----------

class LoginForm(FlaskForm):
    identifier = StringField("Mã TN hoặc số điện thoại phụ huynh", validators=[DataRequired()])
    password = PasswordField("Mật khẩu", validators=[DataRequired()])


class RegisterForm(FlaskForm):
    ma_tn = StringField("Mã thiếu nhi (mã TN)", validators=[DataRequired(), Length(max=20)])
    sdt = StringField("Số điện thoại phụ huynh", validators=[DataRequired(), _phone])
    password = PasswordField("Mật khẩu", validators=[DataRequired(), _min_password])
    password2 = PasswordField(
        "Nhập lại mật khẩu",
        validators=[DataRequired(), EqualTo("password", "Hai mật khẩu không khớp.")],
    )


# ---------- Quản trị ----------

class TinTucForm(FlaskForm):
    tieu_de = StringField("Tiêu đề", validators=[DataRequired(), Length(max=200)])
    loai = SelectField("Loại", choices=[("tin_tuc", "Tin tức"), ("thong_bao", "Thông báo")])
    ngay_dang = DateField("Ngày đăng", validators=[DataRequired()])
    noi_dung = TextAreaField("Nội dung", validators=[DataRequired()])


class GioLeThuongForm(FlaskForm):
    thu = SelectField("Thứ", coerce=int, choices=list(enumerate(THU_LABELS)))
    gio = TimeField("Giờ", validators=[DataRequired()])
    ghi_chu = StringField("Ghi chú", validators=[Optional(), Length(max=200)])


class LeTrongForm(FlaskForm):
    ten_le = StringField("Tên lễ", validators=[DataRequired(), Length(max=200)])
    ngay = DateField("Ngày", validators=[DataRequired()])
    gio = TimeField("Giờ", validators=[DataRequired()])
    ghi_chu = StringField("Ghi chú", validators=[Optional(), Length(max=200)])


class LoiChuaForm(FlaskForm):
    ngay = DateField("Ngày", validators=[DataRequired()])
    trich_dan = StringField("Trích dẫn (ví dụ: Mt 5,1-12)", validators=[Optional(), Length(max=100)])
    noi_dung = TextAreaField("Nội dung (phần trích)", validators=[DataRequired()])
    nguon = StringField("Nguồn", validators=[Optional(), Length(max=200)])


class LichThieuNhiForm(FlaskForm):
    ngay = DateField("Ngày", validators=[DataRequired()])
    noi_dung = TextAreaField("Nội dung", validators=[DataRequired()])


class HinhAnhForm(FlaskForm):
    file = FileField(
        "Ảnh (jpg, png, webp; tối đa 5 MB)",
        validators=[FileRequired("Chưa chọn ảnh."), FileAllowed(["jpg", "jpeg", "png", "webp"], "Chỉ nhận ảnh jpg, png, webp.")],
    )
    chu_thich = StringField("Chú thích", validators=[Optional(), Length(max=300)])
    ngay_dang = DateField("Ngày đăng", validators=[DataRequired()])


class HinhAnhEditForm(FlaskForm):
    chu_thich = StringField("Chú thích", validators=[Optional(), Length(max=300)])
    ngay_dang = DateField("Ngày đăng", validators=[DataRequired()])


class EmptyForm(FlaskForm):
    """Form rỗng, chỉ để có CSRF token cho các nút xóa, đăng xuất."""
