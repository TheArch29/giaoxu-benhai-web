from datetime import date, datetime, time

from app.blueprints.public import thanh_le_ke_tiep
from app.extensions import db
from app.models import GioLeThuong, LeTrong

# 30/11/2026 là Thứ 2 (weekday 0)
THU_2 = date(2026, 11, 30)


def _seed():
    db.session.add_all([
        GioLeThuong(thu=0, gio=time(5)), GioLeThuong(thu=0, gio=time(17, 30)),
        GioLeThuong(thu=1, gio=time(5)),
    ])
    db.session.commit()


def test_le_ke_tiep_trong_ngay(app):
    with app.app_context():
        _seed()
        kq = thanh_le_ke_tiep(datetime.combine(THU_2, time(6)))
        assert kq["gio"] == time(17, 30) and kq["offset"] == 0


def test_le_ke_tiep_sang_ngay_mai_khi_het_le(app):
    with app.app_context():
        _seed()
        kq = thanh_le_ke_tiep(datetime.combine(THU_2, time(20)))
        assert kq["gio"] == time(5) and kq["offset"] == 1


def test_le_trong_som_hon_duoc_uu_tien(app):
    with app.app_context():
        _seed()
        db.session.add(LeTrong(ten_le="Lễ trọng test", ngay=THU_2, gio=time(9)))
        db.session.commit()
        kq = thanh_le_ke_tiep(datetime.combine(THU_2, time(6)))
        assert kq["gio"] == time(9) and kq["ten_le"] == "Lễ trọng test"


def test_khong_co_gio_le(app):
    with app.app_context():
        assert thanh_le_ke_tiep(datetime.combine(THU_2, time(6))) is None


def test_thong_bao_loi_tieng_viet(client):
    page = client.post("/register", data={}).get_data(as_text=True)
    assert "Vui lòng điền mục này." in page and "This field is required" not in page
