import pytest

from app.scoring import KetQuaHocKy, chuyen_can, tb_kiem_tra, trung_binh_2


def test_chuyen_can():
    assert chuyen_can(8, 10) == 8.0
    assert chuyen_can(0, 0) is None


def test_tb_kiem_tra_he_so_1_2_3():
    # (6*1 + 7*2 + 8*3) / 6 = 44/6
    assert tb_kiem_tra(6, 7, 8) == pytest.approx(44 / 6)
    assert tb_kiem_tra(6, None, 8) is None


def test_tb_hoc_ky_va_ca_nam():
    hk1 = KetQuaHocKy(1, 6, 7, 8, so_co_mat=9, tong_so_buoi=10)
    hk2 = KetQuaHocKy(2, 10, 10, 10, so_co_mat=10, tong_so_buoi=10)
    assert hk1.tb_hoc_ky == pytest.approx((44 / 6 + 9) / 2)
    assert hk2.tb_hoc_ky == 10
    assert trung_binh_2(hk1.tb_hoc_ky, hk2.tb_hoc_ky) == pytest.approx(((44 / 6 + 9) / 2 + 10) / 2)
    assert trung_binh_2(hk1.tb_hoc_ky, None) is None
