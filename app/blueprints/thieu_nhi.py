"""Mục Thiếu nhi: lịch sinh hoạt (công khai) và thông tin, điểm (cần đăng nhập)."""
import calendar
from datetime import date

from flask import Blueprint, abort, render_template, request
from flask_login import current_user, login_required

from ..models import Diem, DiemDanh, LichThieuNhi
from ..scoring import tinh_ket_qua_nam
from ..utils import today

bp = Blueprint("thieu_nhi", __name__, url_prefix="/thieu-nhi")


def _parse_thang(raw: str | None) -> date:
    """'2026-12' -> date(2026, 12, 1). Sai định dạng thì lấy tháng hiện tại."""
    try:
        nam, thang = (int(x) for x in (raw or "").split("-"))
        return date(nam, thang, 1)
    except ValueError:
        t = today()
        return date(t.year, t.month, 1)


@bp.route("/lich")
def lich():
    dau_thang = _parse_thang(request.args.get("thang"))
    so_ngay = calendar.monthrange(dau_thang.year, dau_thang.month)[1]
    cuoi_thang = dau_thang.replace(day=so_ngay)
    ds = (
        LichThieuNhi.query.filter(LichThieuNhi.ngay.between(dau_thang, cuoi_thang))
        .order_by(LichThieuNhi.ngay)
        .all()
    )
    thang_truoc = (dau_thang.replace(day=1) - date.resolution).replace(day=1)
    thang_sau = cuoi_thang + date.resolution
    return render_template(
        "thieu_nhi/lich.html",
        ds=ds,
        dau_thang=dau_thang,
        thang_truoc=thang_truoc,
        thang_sau=thang_sau,
    )


@bp.route("/thong-tin")
@login_required
def thong_tin():
    if current_user.is_admin or not current_user.thieu_nhi:
        abort(403)
    tn = current_user.thieu_nhi

    # Các năm học có dữ liệu điểm hoặc điểm danh, mới nhất trước
    nam_hoc_list = sorted(
        {d.nam_hoc for d in Diem.query.filter_by(ma_tn=tn.ma_tn)}
        | {d.nam_hoc for d in DiemDanh.query.filter_by(ma_tn=tn.ma_tn)},
        reverse=True,
    )
    nam_hoc = request.args.get("nam_hoc")
    if nam_hoc not in nam_hoc_list:
        nam_hoc = nam_hoc_list[0] if nam_hoc_list else None

    hoc_ky, tb_nam = tinh_ket_qua_nam(tn.ma_tn, nam_hoc) if nam_hoc else ([], None)
    return render_template(
        "thieu_nhi/thong_tin.html",
        tn=tn,
        nam_hoc=nam_hoc,
        nam_hoc_list=nam_hoc_list,
        hoc_ky=hoc_ky,
        tb_nam=tb_nam,
    )
