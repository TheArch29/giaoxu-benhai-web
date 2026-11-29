"""Các trang công khai: mọi người xem được, không cần đăng nhập."""
from flask import Blueprint, abort, render_template, request

from ..extensions import db
from ..models import GioLeThuong, HinhAnh, LeTrong, LoiChua, TinTuc
from ..utils import today

bp = Blueprint("public", __name__)

LOAI_TIN = {"tin_tuc": "Tin tức", "thong_bao": "Thông báo"}


def gio_le_trong_ngay(ngay):
    """Giờ lễ của một ngày: lễ thường theo thứ + lễ trọng đúng ngày đó."""
    le_thuong = GioLeThuong.query.filter_by(thu=ngay.weekday()).order_by(GioLeThuong.gio).all()
    le_trong = LeTrong.query.filter_by(ngay=ngay).order_by(LeTrong.gio).all()
    return le_thuong, le_trong


@bp.route("/")
def home():
    hom_nay = today()
    le_thuong, le_trong = gio_le_trong_ngay(hom_nay)
    return render_template(
        "public/home.html",
        hom_nay=hom_nay,
        le_thuong=le_thuong,
        le_trong=le_trong,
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
        "public/gio_le.html", theo_thu=theo_thu, le_trong_sap_toi=le_trong_sap_toi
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
