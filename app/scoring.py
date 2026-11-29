"""Cách tính điểm theo mục 7 của bản kế hoạch. Điểm trung bình KHÔNG lưu trong database.

- Chuyên cần   = số buổi có mặt / tổng số buổi × 10
- TB kiểm tra  = (15p × 1 + 1 tiết × 2 + cuối kỳ × 3) / 6
- TB học kỳ    = (TB kiểm tra + chuyên cần) / 2
- TB cả năm    = (TB HK1 + TB HK2) / 2

Thiếu bất kỳ đầu điểm nào thì kết quả tương ứng là None (hiển thị "chưa có").
"""
from dataclasses import dataclass


def chuyen_can(so_co_mat: int, tong_so_buoi: int) -> float | None:
    if tong_so_buoi <= 0:
        return None
    return so_co_mat / tong_so_buoi * 10


def tb_kiem_tra(d15p: float | None, d1tiet: float | None, dck: float | None) -> float | None:
    if d15p is None or d1tiet is None or dck is None:
        return None
    return (d15p * 1 + d1tiet * 2 + dck * 3) / 6


def trung_binh_2(a: float | None, b: float | None) -> float | None:
    if a is None or b is None:
        return None
    return (a + b) / 2


@dataclass
class KetQuaHocKy:
    hoc_ky: int
    diem_15p: float | None
    diem_1_tiet: float | None
    diem_cuoi_ky: float | None
    so_co_mat: int
    tong_so_buoi: int

    @property
    def chuyen_can(self) -> float | None:
        return chuyen_can(self.so_co_mat, self.tong_so_buoi)

    @property
    def tb_kiem_tra(self) -> float | None:
        return tb_kiem_tra(self.diem_15p, self.diem_1_tiet, self.diem_cuoi_ky)

    @property
    def tb_hoc_ky(self) -> float | None:
        return trung_binh_2(self.tb_kiem_tra, self.chuyen_can)


def tinh_ket_qua_nam(ma_tn: str, nam_hoc: str) -> tuple[list[KetQuaHocKy], float | None]:
    """Trả về (kết quả HK1, HK2) và TB cả năm của một em trong một năm học."""
    from .models import Diem, DiemDanh

    ket_qua = []
    for hk in (1, 2):
        diem = Diem.query.filter_by(ma_tn=ma_tn, nam_hoc=nam_hoc, hoc_ky=hk).first()
        buoi = DiemDanh.query.filter_by(ma_tn=ma_tn, nam_hoc=nam_hoc, hoc_ky=hk).all()
        ket_qua.append(
            KetQuaHocKy(
                hoc_ky=hk,
                diem_15p=diem.diem_15p if diem else None,
                diem_1_tiet=diem.diem_1_tiet if diem else None,
                diem_cuoi_ky=diem.diem_cuoi_ky if diem else None,
                so_co_mat=sum(1 for b in buoi if b.co_mat),
                tong_so_buoi=len(buoi),
            )
        )
    tb_nam = trung_binh_2(ket_qua[0].tb_hoc_ky, ket_qua[1].tb_hoc_ky)
    return ket_qua, tb_nam
