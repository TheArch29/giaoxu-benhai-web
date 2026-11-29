import io
from datetime import date, time, timedelta

from app.extensions import db
from app.models import Diem, DiemDanh, GioLeThuong, HinhAnh, LeTrong, LoiChua, TinTuc
from app.utils import today

from .conftest import login, register

PUBLIC = ["/", "/thong-tin", "/gio-le", "/loi-chua", "/tin-tuc", "/hinh-anh", "/lien-he",
          "/thieu-nhi/lich", "/thieu-nhi/lich?thang=2026-13", "/login", "/register"]


def test_trang_cong_khai_mo_duoc(client):
    for url in PUBLIC:
        assert client.get(url).status_code == 200, url


def test_trang_thong_tin_thieu_nhi_can_dang_nhap(client):
    r = client.get("/thieu-nhi/thong-tin")
    assert r.status_code == 302 and "/login" in r.location


def test_admin_can_quyen_admin(client):
    assert client.get("/admin/").status_code == 302
    register(client, "TN001")
    assert client.get("/admin/").status_code == 403


def test_admin_khong_xem_trang_diem(client):
    login(client, "admin", "admin-pass-123")
    assert client.get("/thieu-nhi/thong-tin").status_code == 403


def test_trang_chu_hien_gio_le_hom_nay(client, app):
    with app.app_context():
        t = today()
        db.session.add(GioLeThuong(thu=t.weekday(), gio=time(5, 0)))
        db.session.add(LeTrong(ten_le="Lễ test", ngay=t, gio=time(9, 30)))
        db.session.add(LoiChua(ngay=t, trich_dan="Test 1,1", noi_dung="Nội dung test"))
        db.session.commit()
    page = client.get("/").get_data(as_text=True)
    assert "05:00" in page and "Lễ test" in page and "Nội dung test" in page


def test_gio_le_chi_hien_le_trong_sap_toi(client, app):
    with app.app_context():
        db.session.add(LeTrong(ten_le="Đã qua", ngay=today() - timedelta(days=1), gio=time(8)))
        db.session.add(LeTrong(ten_le="Sắp tới", ngay=today() + timedelta(days=3), gio=time(8)))
        db.session.commit()
    page = client.get("/gio-le").get_data(as_text=True)
    assert "Sắp tới" in page and "Đã qua" not in page


def test_trang_diem_tinh_dung(client, app):
    with app.app_context():
        db.session.add(Diem(ma_tn="TN001", nam_hoc="2026-2027", hoc_ky=1, diem_15p=6, diem_1_tiet=7, diem_cuoi_ky=8))
        for i in range(10):
            db.session.add(DiemDanh(ma_tn="TN001", nam_hoc="2026-2027", hoc_ky=1,
                                    ngay=date(2026, 9, 1) + timedelta(days=7 * i), co_mat=i < 9))
        db.session.commit()
    register(client, "TN001")
    page = client.get("/thieu-nhi/thong-tin").get_data(as_text=True)
    assert "7.33" in page      # TB kiểm tra = 44/6
    assert "9.00" in page      # chuyên cần 9/10
    assert "8.17" in page      # TB HK1 = (7.333 + 9) / 2
    assert "9/10 buổi" in page


def test_admin_them_sua_xoa_tin(client, app):
    login(client, "admin", "admin-pass-123")
    client.post("/admin/tin-tuc/them", data={"tieu_de": "Tin A", "loai": "thong_bao",
                                             "ngay_dang": "2026-11-29", "noi_dung": "Nội dung A"})
    with app.app_context():
        tin = TinTuc.query.one()
        tin_id = tin.id
        assert tin.loai == "thong_bao"
    client.post(f"/admin/tin-tuc/{tin_id}/sua", data={"tieu_de": "Tin B", "loai": "tin_tuc",
                                                      "ngay_dang": "2026-11-29", "noi_dung": "Nội dung B"})
    assert "Tin B" in client.get(f"/tin-tuc/{tin_id}").get_data(as_text=True)
    assert "Xóa" in client.get(f"/admin/tin-tuc/{tin_id}/xoa").get_data(as_text=True)
    client.post(f"/admin/tin-tuc/{tin_id}/xoa")
    with app.app_context():
        assert TinTuc.query.count() == 0


def test_admin_loi_chua_trung_ngay_bao_loi(client, app):
    login(client, "admin", "admin-pass-123")
    data = {"ngay": "2026-11-29", "noi_dung": "X"}
    client.post("/admin/loi-chua/them", data=data)
    r = client.post("/admin/loi-chua/them", data=data)
    assert "trùng" in r.get_data(as_text=True)
    with app.app_context():
        assert LoiChua.query.count() == 1


def test_admin_upload_va_xoa_anh(client, app):
    login(client, "admin", "admin-pass-123")
    client.post("/admin/hinh-anh/them", data={
        "file": (io.BytesIO(b"fake-png"), "anh test.png"),
        "chu_thich": "Ảnh test", "ngay_dang": "2026-11-29",
    }, content_type="multipart/form-data")
    with app.app_context():
        anh = HinhAnh.query.one()
        path = app.config["UPLOAD_FOLDER"] / anh.duong_dan
        assert path.exists() and anh.duong_dan.endswith(".png")
        anh_id = anh.id
    client.post(f"/admin/hinh-anh/{anh_id}/xoa")
    assert not path.exists()


def test_admin_tu_choi_file_khong_phai_anh(client, app):
    login(client, "admin", "admin-pass-123")
    client.post("/admin/hinh-anh/them", data={
        "file": (io.BytesIO(b"x"), "virus.exe"), "ngay_dang": "2026-11-29",
    }, content_type="multipart/form-data")
    with app.app_context():
        assert HinhAnh.query.count() == 0
