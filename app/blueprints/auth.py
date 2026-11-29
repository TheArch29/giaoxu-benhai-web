"""Đăng nhập, đăng ký, đăng xuất.

Quy tắc theo bản kế hoạch (mục 6), có bổ sung bước khớp SĐT phụ huynh:
- Đăng ký: mã TN + SĐT phụ huynh + mật khẩu. Mã TN phải có trong bảng thieu_nhi và
  SĐT phải khớp với SĐT Ban học tập đã lưu. Mỗi mã TN 1 tài khoản, mỗi SĐT tối đa 3.
- Đăng nhập bằng mã TN: tìm đúng một tài khoản.
- Đăng nhập bằng SĐT: so mật khẩu với tối đa 3 tài khoản gắn với số đó. Khớp 1 em thì
  vào thẳng, khớp nhiều em thì hiện danh sách để chọn, không khớp thì báo sai.
- Admin đăng nhập bằng tên đăng nhập riêng.
"""
from urllib.parse import urlsplit

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user

from ..extensions import db
from ..forms import EmptyForm, LoginForm, RegisterForm
from ..models import ThieuNhi, User
from ..utils import is_phone, normalize_phone

bp = Blueprint("auth", __name__)

SESSION_CHON_TK = "chon_tai_khoan"
SAI_THONG_TIN = "Sai thông tin đăng nhập."


def _trang_sau_dang_nhap(user: User) -> str:
    nxt = request.args.get("next", "")
    # Chỉ chấp nhận đường dẫn nội bộ, tránh bị chuyển hướng sang trang lạ
    if nxt.startswith("/") and not nxt.startswith("//") and not urlsplit(nxt).netloc:
        return nxt
    return url_for("admin.index") if user.is_admin else url_for("thieu_nhi.thong_tin")


def tim_tai_khoan(identifier: str, password: str) -> list[User]:
    """Trả về danh sách tài khoản khớp mật khẩu (0, 1 hoặc nhiều)."""
    identifier = identifier.strip()

    admin = User.query.filter_by(username=identifier, role="admin").first()
    if admin:
        return [admin] if admin.check_password(password) else []

    theo_ma = User.query.filter_by(ma_tn=identifier, role="user").first()
    if theo_ma:
        return [theo_ma] if theo_ma.check_password(password) else []

    if is_phone(identifier):
        ds = User.query.filter_by(sdt=normalize_phone(identifier), role="user").all()
        return [u for u in ds if u.check_password(password)]

    return []


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(_trang_sau_dang_nhap(current_user))
    form = LoginForm()
    if form.validate_on_submit():
        khop = tim_tai_khoan(form.identifier.data, form.password.data)
        if len(khop) == 1:
            login_user(khop[0])
            return redirect(_trang_sau_dang_nhap(khop[0]))
        if len(khop) > 1:
            session[SESSION_CHON_TK] = [u.id for u in khop]
            return redirect(url_for("auth.chon_tai_khoan"))
        flash(SAI_THONG_TIN, "error")
    return render_template("auth/login.html", form=form)


@bp.route("/chon-tai-khoan", methods=["GET", "POST"])
def chon_tai_khoan():
    ids = session.get(SESSION_CHON_TK) or []
    if not ids:
        return redirect(url_for("auth.login"))
    ds = User.query.filter(User.id.in_(ids)).all()
    form = EmptyForm()
    if form.validate_on_submit():
        chon = request.form.get("user_id", type=int)
        if chon in ids:
            session.pop(SESSION_CHON_TK, None)
            user = db.session.get(User, chon)
            login_user(user)
            return redirect(url_for("thieu_nhi.thong_tin"))
        flash("Vui lòng chọn một tài khoản.", "error")
    return render_template("auth/chon_tai_khoan.html", ds=ds, form=form)


@bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("public.home"))
    form = RegisterForm()
    if form.validate_on_submit():
        ma_tn = form.ma_tn.data.strip()
        sdt = normalize_phone(form.sdt.data)
        tn = db.session.get(ThieuNhi, ma_tn)

        if not tn or not tn.sdt_phu_huynh or normalize_phone(tn.sdt_phu_huynh) != sdt:
            flash(
                "Mã TN hoặc số điện thoại không khớp với dữ liệu của Ban học tập. "
                "Nếu chắc chắn đúng, vui lòng liên hệ Ban học tập.",
                "error",
            )
        elif User.query.filter_by(ma_tn=ma_tn).first():
            flash("Mã TN này đã có tài khoản. Nếu quên mật khẩu, vui lòng liên hệ Ban học tập.", "error")
        elif User.query.filter_by(sdt=sdt).count() >= current_app.config["MAX_ACCOUNTS_PER_PHONE"]:
            flash(
                f"Số điện thoại này đã tạo đủ {current_app.config['MAX_ACCOUNTS_PER_PHONE']} tài khoản.",
                "error",
            )
        else:
            user = User(ma_tn=ma_tn, sdt=sdt, role="user")
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash("Đăng ký thành công.", "success")
            return redirect(url_for("thieu_nhi.thong_tin"))
    return render_template("auth/register.html", form=form)


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    if EmptyForm().validate_on_submit():
        logout_user()
        flash("Đã đăng xuất.", "success")
    return redirect(url_for("public.home"))
