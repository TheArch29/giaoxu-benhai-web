from app.extensions import db
from app.models import User

from .conftest import login, register


def test_dang_ky_thanh_cong_va_chuan_hoa_sdt(client, app):
    r = register(client, "TN001", sdt="+84 900.000.001")
    assert r.status_code == 302 and r.location.endswith("/thieu-nhi/thong-tin")
    with app.app_context():
        assert User.query.filter_by(ma_tn="TN001").one().sdt == "0900000001"


def test_dang_ky_sai_sdt_bi_tu_choi(client, app):
    r = register(client, "TN001", sdt="0999999999")
    assert "không khớp" in r.get_data(as_text=True)
    with app.app_context():
        assert User.query.filter_by(ma_tn="TN001").count() == 0


def test_dang_ky_ma_tn_khong_ton_tai(client):
    assert "không khớp" in register(client, "KHONGCO").get_data(as_text=True)


def test_dang_ky_khi_chua_co_sdt_phu_huynh(client):
    assert "không khớp" in register(client, "TN005").get_data(as_text=True)


def test_moi_ma_tn_chi_mot_tai_khoan(client):
    register(client, "TN001")
    client.post("/logout")
    r = register(client, "TN001")
    assert "đã có tài khoản" in r.get_data(as_text=True)


def test_moi_sdt_toi_da_3_tai_khoan(client, app):
    for ma in ("TN001", "TN002", "TN003"):
        register(client, ma)
        client.post("/logout")
    r = register(client, "TN004")
    assert "đủ 3 tài khoản" in r.get_data(as_text=True)
    with app.app_context():
        assert User.query.filter_by(sdt="0900000001").count() == 3


def test_mat_khau_duoc_ma_hoa(client, app):
    register(client, "TN001", password="matkhau123")
    with app.app_context():
        u = User.query.filter_by(ma_tn="TN001").one()
        assert u.password_hash != "matkhau123" and u.check_password("matkhau123")


def test_dang_nhap_bang_ma_tn(client):
    register(client, "TN001")
    client.post("/logout")
    assert login(client, "TN001", "matkhau123").location.endswith("/thieu-nhi/thong-tin")
    client.post("/logout")
    assert "Sai thông tin" in login(client, "TN001", "sai-mat-khau").get_data(as_text=True)


def test_dang_nhap_bang_sdt_khop_mot_em(client):
    register(client, "TN001", password="matkhau-mot")
    client.post("/logout")
    register(client, "TN002", password="matkhau-hai")
    client.post("/logout")
    r = login(client, "0900000001", "matkhau-hai")
    assert r.location.endswith("/thieu-nhi/thong-tin")
    assert "Em Hai" in client.get("/thieu-nhi/thong-tin").get_data(as_text=True)


def test_dang_nhap_bang_sdt_khop_nhieu_em_thi_chon(client, app):
    register(client, "TN001")
    client.post("/logout")
    register(client, "TN002")
    client.post("/logout")
    r = login(client, "0900000001", "matkhau123")
    assert r.location.endswith("/chon-tai-khoan")
    page = client.get("/chon-tai-khoan").get_data(as_text=True)
    assert "Em Một" in page and "Em Hai" in page
    with app.app_context():
        uid = User.query.filter_by(ma_tn="TN002").one().id
    client.post("/chon-tai-khoan", data={"user_id": uid})
    assert "Em Hai" in client.get("/thieu-nhi/thong-tin").get_data(as_text=True)


def test_chon_tai_khoan_khong_cho_chon_id_ngoai_danh_sach(client, app):
    register(client, "TN001")
    client.post("/logout")
    register(client, "TN002")
    client.post("/logout")
    login(client, "0900000001", "matkhau123")
    with app.app_context():
        admin_id = User.query.filter_by(role="admin").one().id
    client.post("/chon-tai-khoan", data={"user_id": admin_id})
    assert client.get("/admin/").status_code == 302  # vẫn chưa đăng nhập


def test_dang_nhap_bang_sdt_khong_khop(client):
    register(client, "TN001")
    client.post("/logout")
    assert "Sai thông tin" in login(client, "0900000001", "sai").get_data(as_text=True)


def test_khong_redirect_ra_trang_ngoai(client):
    register(client, "TN001")
    client.post("/logout")
    r = client.post("/login?next=//evil.example", data={"identifier": "TN001", "password": "matkhau123"})
    assert r.location.endswith("/thieu-nhi/thong-tin")
