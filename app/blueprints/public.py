"""Các trang công khai: mọi người xem được, không cần đăng nhập."""
from datetime import timedelta

from flask import Blueprint, abort, render_template, request

from ..extensions import db
from ..models import GioLeThuong, HinhAnh, LeTrong, LichThieuNhi, LoiChua, TinTuc
from ..utils import now_vn, today

bp = Blueprint("public", __name__)

LOAI_TIN = {"tin_tuc": "Tin tức", "thong_bao": "Thông báo"}


def gio_le_trong_ngay(ngay):
    """Giờ lễ của một ngày: lễ thường theo thứ + lễ trọng đúng ngày đó."""
    le_thuong = GioLeThuong.query.filter_by(thu=ngay.weekday()).order_by(GioLeThuong.gio).all()
    le_trong = LeTrong.query.filter_by(ngay=ngay).order_by(LeTrong.gio).all()
    return le_thuong, le_trong


def thanh_le_ke_tiep(now):
    """Thánh lễ gần nhất sau thời điểm `now` (tìm trong 7 ngày tới), hoặc None."""
    for offset in range(8):
        ngay = now.date() + timedelta(days=offset)
        le_thuong, le_trong = gio_le_trong_ngay(ngay)
        ds = sorted(
            [(le.gio, None) for le in le_thuong] + [(le.gio, le.ten_le) for le in le_trong],
            key=lambda x: x[0],
        )
        for gio, ten_le in ds:
            if offset > 0 or gio > now.time():
                return {"ngay": ngay, "gio": gio, "ten_le": ten_le, "offset": offset}
    return None


@bp.route("/")
def home():
    now = now_vn()
    hom_nay = now.date()
    le_thuong, le_trong = gio_le_trong_ngay(hom_nay)
    return render_template(
        "public/home.html",
        hom_nay=hom_nay,
        gio_hien_tai=now.time(),
        le_thuong=le_thuong,
        le_trong=le_trong,
        ke_tiep=thanh_le_ke_tiep(now),
        lich_sap_toi=LichThieuNhi.query.filter(LichThieuNhi.ngay >= hom_nay)
        .order_by(LichThieuNhi.ngay)
        .limit(3)
        .all(),
        loi_chua=LoiChua.query.filter_by(ngay=hom_nay).first(),
        tin_moi=TinTuc.query.order_by(TinTuc.ngay_dang.desc(), TinTuc.id.desc()).limit(3).all(),
        LOAI_TIN=LOAI_TIN,
    )


@bp.route("/thong-tin")
def thong_tin():
    return render_template("public/thong_tin.html")


@bp.route("/gio-le")
def gio_le():
    le_thuong = GioLeThuong.query.order_by(GioLeThuong.thu, GioLeThuong.gio).all()
    theo_thu: dict[int, list[GioLeThuong]] = {}
    for le in le_thuong:
        theo_thu.setdefault(le.thu, []).append(le)
    le_trong_sap_toi = (
        LeTrong.query.filter(LeTrong.ngay >= today())
        .order_by(LeTrong.ngay, LeTrong.gio)
        .all()
    )
    return render_template(
        "public/gio_le.html",
        theo_thu=theo_thu,
        le_trong_sap_toi=le_trong_sap_toi,
        thu_hom_nay=today().weekday(),
    )


@bp.route("/loi-chua")
def loi_chua():
    hom_nay = today()
    return render_template(
        "public/loi_chua.html",
        hom_nay=hom_nay,
        loi_chua=LoiChua.query.filter_by(ngay=hom_nay).first(),
    )


@bp.route("/tin-tuc")
def tin_tuc():
    loai = request.args.get("loai")
    query = TinTuc.query
    if loai in LOAI_TIN:
        query = query.filter_by(loai=loai)
    else:
        loai = None
    trang = request.args.get("trang", 1, type=int)
    ds = query.order_by(TinTuc.ngay_dang.desc(), TinTuc.id.desc()).paginate(
        page=trang, per_page=10, error_out=False
    )
    return render_template("public/tin_tuc.html", ds=ds, loai=loai, LOAI_TIN=LOAI_TIN)


@bp.route("/tin-tuc/<int:tin_id>")
def tin_chi_tiet(tin_id):
    tin = db.session.get(TinTuc, tin_id) or abort(404)
    return render_template("public/tin_chi_tiet.html", tin=tin, LOAI_TIN=LOAI_TIN)


@bp.route("/hinh-anh")
def hinh_anh():
    trang = request.args.get("trang", 1, type=int)
    ds = HinhAnh.query.order_by(HinhAnh.ngay_dang.desc(), HinhAnh.id.desc()).paginate(
        page=trang, per_page=24, error_out=False
    )
    return render_template("public/hinh_anh.html", ds=ds)


@bp.route("/lien-he")
def lien_he():
    return render_template("public/lien_he.html")
