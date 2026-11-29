"""Trang quản trị: chỉ admin. Thêm, sửa, xóa nội dung chung.

Không có chức năng sửa thiếu nhi, điểm, điểm danh: các bảng đó đồng bộ từ nền tảng
quản lý lớp (theo mục 6 của bản kế hoạch).
"""
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from flask import Blueprint, abort, current_app, flash, redirect, render_template, url_for
from flask_login import current_user
from sqlalchemy.exc import IntegrityError
from werkzeug.utils import secure_filename

from ..extensions import db
from ..forms import (
    EmptyForm,
    GioLeThuongForm,
    HinhAnhEditForm,
    HinhAnhForm,
    LeTrongForm,
    LichThieuNhiForm,
    LoiChuaForm,
    TinTucForm,
)
from ..models import GioLeThuong, HinhAnh, LeTrong, LichThieuNhi, LoiChua, TinTuc, ThieuNhi, User
from ..utils import today

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.before_request
def chi_admin():
    if not current_user.is_authenticated:
        return redirect(url_for("auth.login", next="/admin/"))
    if not current_user.is_admin:
        abort(403)


# ---------- Định nghĩa các mục quản lý ----------

def _ngay(d):
    return d.strftime("%d/%m/%Y") if d else ""


def _gio(t):
    return t.strftime("%H:%M") if t else ""


def _ngan(s, n=60):
    s = (s or "").replace("\n", " ")
    return s if len(s) <= n else s[: n - 1] + "…"


def _luu_anh(form, obj):
    """Lưu file ảnh vào static/uploads với tên ngẫu nhiên (tránh trùng, tránh tên lạ)."""
    f = form.file.data
    ext = secure_filename(f.filename).rsplit(".", 1)[-1].lower()
    ten = f"{uuid.uuid4().hex}.{ext}"
    f.save(Path(current_app.config["UPLOAD_FOLDER"]) / ten)
    obj.duong_dan = ten
    obj.chu_thich = form.chu_thich.data
    obj.ngay_dang = form.ngay_dang.data


def _xoa_file_anh(obj):
    path = Path(current_app.config["UPLOAD_FOLDER"]) / obj.duong_dan
    path.unlink(missing_ok=True)


@dataclass
class Muc:
    title: str
    model: type
    form: type
    order_by: Callable
    columns: list[tuple[str, Callable]]
    create_form: type | None = None
    on_create: Callable | None = None  # tự gán dữ liệu thay cho populate_obj
    on_delete: Callable | None = None
    defaults: dict = field(default_factory=dict)  # giá trị mặc định khi thêm mới


MUC: dict[str, Muc] = {
    "tin-tuc": Muc(
        title="Tin tức, thông báo",
        model=TinTuc,
        form=TinTucForm,
        order_by=lambda: (TinTuc.ngay_dang.desc(), TinTuc.id.desc()),
        columns=[
            ("Ngày đăng", lambda o: _ngay(o.ngay_dang)),
            ("Loại", lambda o: "Thông báo" if o.loai == "thong_bao" else "Tin tức"),
            ("Tiêu đề", lambda o: o.tieu_de),
        ],
        defaults={"ngay_dang": today},
    ),
    "gio-le-thuong": Muc(
        title="Giờ lễ thường",
        model=GioLeThuong,
        form=GioLeThuongForm,
        order_by=lambda: (GioLeThuong.thu, GioLeThuong.gio),
        columns=[
            ("Thứ", lambda o: o.thu_label),
            ("Giờ", lambda o: _gio(o.gio)),
            ("Ghi chú", lambda o: o.ghi_chu or ""),
        ],
    ),
    "le-trong": Muc(
        title="Lễ trọng",
        model=LeTrong,
        form=LeTrongForm,
        order_by=lambda: (LeTrong.ngay.desc(), LeTrong.gio),
        columns=[
            ("Ngày", lambda o: _ngay(o.ngay)),
            ("Giờ", lambda o: _gio(o.gio)),
            ("Tên lễ", lambda o: o.ten_le),
            ("Ghi chú", lambda o: o.ghi_chu or ""),
        ],
    ),
    "loi-chua": Muc(
        title="Lời Chúa hằng ngày",
        model=LoiChua,
        form=LoiChuaForm,
        order_by=lambda: (LoiChua.ngay.desc(),),
        columns=[
            ("Ngày", lambda o: _ngay(o.ngay)),
            ("Trích dẫn", lambda o: o.trich_dan or ""),
            ("Nội dung", lambda o: _ngan(o.noi_dung)),
        ],
        defaults={"ngay": today},
    ),
    "lich-thieu-nhi": Muc(
        title="Lịch sinh hoạt thiếu nhi",
        model=LichThieuNhi,
        form=LichThieuNhiForm,
        order_by=lambda: (LichThieuNhi.ngay.desc(),),
        columns=[
            ("Ngày", lambda o: _ngay(o.ngay)),
            ("Nội dung", lambda o: _ngan(o.noi_dung)),
        ],
    ),
    "hinh-anh": Muc(
        title="Hình ảnh",
        model=HinhAnh,
        form=HinhAnhEditForm,
        create_form=HinhAnhForm,
        order_by=lambda: (HinhAnh.ngay_dang.desc(), HinhAnh.id.desc()),
        columns=[
            ("Ngày đăng", lambda o: _ngay(o.ngay_dang)),
            ("Chú thích", lambda o: o.chu_thich or ""),
        ],
        on_create=_luu_anh,
        on_delete=_xoa_file_anh,
        defaults={"ngay_dang": today},
    ),
}


def _get_muc(slug: str) -> Muc:
    return MUC.get(slug) or abort(404)


def _commit(thanh_cong: str) -> bool:
    try:
        db.session.commit()
        flash(thanh_cong, "success")
        return True
    except IntegrityError:
        db.session.rollback()
        flash("Dữ liệu bị trùng (ví dụ ngày này đã có Lời Chúa). Vui lòng kiểm tra lại.", "error")
        return False


# ---------- Routes ----------

@bp.route("/")
def index():
    thong_ke = {slug: (m.title, m.model.query.count()) for slug, m in MUC.items()}
    return render_template(
        "admin/index.html",
        thong_ke=thong_ke,
        so_thieu_nhi=ThieuNhi.query.count(),
        so_tai_khoan=User.query.filter_by(role="user").count(),
    )


@bp.route("/<slug>/")
def danh_sach(slug):
    muc = _get_muc(slug)
    ds = muc.model.query.order_by(*muc.order_by()).all()
    rows = [(o, [fn(o) for _, fn in muc.columns]) for o in ds]
    return render_template("admin/list.html", slug=slug, muc=muc, rows=rows, form=EmptyForm())


@bp.route("/<slug>/them", methods=["GET", "POST"])
def them(slug):
    muc = _get_muc(slug)
    form = (muc.create_form or muc.form)()
    if not form.is_submitted():
        for name, fn in muc.defaults.items():
            getattr(form, name).data = fn()
    if form.validate_on_submit():
        obj = muc.model()
        if muc.on_create:
            muc.on_create(form, obj)
        else:
            form.populate_obj(obj)
        db.session.add(obj)
        if _commit("Đã thêm."):
            return redirect(url_for("admin.danh_sach", slug=slug))
    return render_template("admin/form.html", slug=slug, muc=muc, form=form, tieu_de="Thêm mới")


@bp.route("/<slug>/<int:obj_id>/sua", methods=["GET", "POST"])
def sua(slug, obj_id):
    muc = _get_muc(slug)
    obj = db.session.get(muc.model, obj_id) or abort(404)
    form = muc.form(obj=obj)
    if form.validate_on_submit():
        form.populate_obj(obj)
        if _commit("Đã lưu thay đổi."):
            return redirect(url_for("admin.danh_sach", slug=slug))
    return render_template("admin/form.html", slug=slug, muc=muc, form=form, tieu_de="Sửa", obj=obj)


@bp.route("/<slug>/<int:obj_id>/xoa", methods=["GET", "POST"])
def xoa(slug, obj_id):
    """GET: trang xác nhận. POST: xóa thật (không dùng JavaScript để hỏi xác nhận)."""
    muc = _get_muc(slug)
    obj = db.session.get(muc.model, obj_id) or abort(404)
    form = EmptyForm()
    if form.validate_on_submit():
        if muc.on_delete:
            muc.on_delete(obj)
        db.session.delete(obj)
        _commit("Đã xóa.")
        return redirect(url_for("admin.danh_sach", slug=slug))
    mo_ta = " · ".join(fn(obj) for _, fn in muc.columns if fn(obj))
    return render_template("admin/confirm_delete.html", slug=slug, muc=muc, form=form, mo_ta=mo_ta)
