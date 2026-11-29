"""Dữ liệu ở đây là dữ liệu GIẢ chỉ dùng cho test, không phải nội dung của giáo xứ."""
from datetime import date

import pytest

from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import Lop, ThieuNhi, User


class _Cfg(TestConfig):
    pass


@pytest.fixture
def app(tmp_path):
    _Cfg.UPLOAD_FOLDER = tmp_path / "uploads"
    app = create_app(_Cfg)
    with app.app_context():
        db.create_all()
        lop = Lop(ten_lop="Test-1")
        db.session.add(lop)
        db.session.flush()
        db.session.add_all(
            [
                ThieuNhi(ma_tn="TN001", ten_thanh="Test", ho_ten="Em Một", lop_id=lop.id, sdt_phu_huynh="0900000001"),
                ThieuNhi(ma_tn="TN002", ho_ten="Em Hai", lop_id=lop.id, sdt_phu_huynh="0900000001"),
                ThieuNhi(ma_tn="TN003", ho_ten="Em Ba", lop_id=lop.id, sdt_phu_huynh="0900000001"),
                ThieuNhi(ma_tn="TN004", ho_ten="Em Bốn", lop_id=lop.id, sdt_phu_huynh="0900000001"),
                ThieuNhi(ma_tn="TN005", ho_ten="Em Năm", lop_id=lop.id, sdt_phu_huynh=None),
            ]
        )
        admin = User(username="admin", role="admin")
        admin.set_password("admin-pass-123")
        db.session.add(admin)
        db.session.commit()
        yield app
        db.session.remove()


@pytest.fixture
def client(app):
    return app.test_client()


def register(client, ma_tn, sdt="0900000001", password="matkhau123"):
    return client.post(
        "/register",
        data={"ma_tn": ma_tn, "sdt": sdt, "password": password, "password2": password},
    )


def login(client, identifier, password):
    return client.post("/login", data={"identifier": identifier, "password": password})
