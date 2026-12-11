from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F, Sum
from django.utils import timezone

from .models import ChiTietDonHang, DonHang, SanPham


def _kiem_tra_ton(so_luong_theo_ma):
    if not so_luong_theo_ma:
        raise ValidationError('Phiếu xuất phải có ít nhất một thiết bị.')

    thiet_bi = {
        san_pham.pk: san_pham
        for san_pham in SanPham.objects.select_for_update().filter(
            pk__in=so_luong_theo_ma,
        ).order_by('pk')
    }
    for ma, so_luong in so_luong_theo_ma.items():
        san_pham = thiet_bi.get(ma)
        if san_pham is None or san_pham.trang_thai != SanPham.TrangThai.DANG_BAN:
            raise ValidationError(f'{san_pham or ma} hiện không được xuất kho.')
        if so_luong > san_pham.so_luong:
            raise ValidationError(
                f'{san_pham} còn {san_pham.so_luong} chiếc, phiếu cần {so_luong}.',
            )
    return thiet_bi


@transaction.atomic
def luu_don_hang(don_hang, so_luong_theo_ma):
    thiet_bi = _kiem_tra_ton(so_luong_theo_ma)
    chi_tiet = [
        ChiTietDonHang(
            don_hang=don_hang, san_pham_id=ma, so_luong=so_luong, don_gia=thiet_bi[ma].gia,
        )
        for ma, so_luong in so_luong_theo_ma.items()
    ]
    don_hang.tong_tien = sum(dong.thanh_tien for dong in chi_tiet)
    if don_hang.tong_tien > Decimal('9999999999999.99'):
        raise ValidationError('Tổng tiền phiếu xuất vượt giới hạn cho phép.')

    don_hang.ngay_dat = timezone.now()
    don_hang.trang_thai = DonHang.TrangThai.CHO_XAC_NHAN
    don_hang.dia_chi_giao = don_hang.dia_chi_giao or don_hang.khach_hang.dia_chi
    don_hang.save()
    ChiTietDonHang.objects.bulk_create(chi_tiet)


@transaction.atomic
def xu_ly_don_hang(ma_don, trang_thai_moi):
    don_hang = DonHang.objects.select_for_update().get(pk=ma_don)
    if don_hang.trang_thai == trang_thai_moi:
        return False
    if don_hang.trang_thai != DonHang.TrangThai.CHO_XAC_NHAN:
        raise ValidationError('Chỉ xử lý được phiếu đang chờ xuất.')

    if trang_thai_moi == DonHang.TrangThai.HOAN_THANH:
        so_luong_theo_ma = dict(
            ChiTietDonHang.objects.filter(don_hang=don_hang).values('san_pham_id').annotate(
                tong_so_luong=Sum('so_luong'),
            ).values_list('san_pham_id', 'tong_so_luong'),
        )
        _kiem_tra_ton(so_luong_theo_ma)
        for ma, so_luong in so_luong_theo_ma.items():
            SanPham.objects.filter(pk=ma).update(so_luong=F('so_luong') - so_luong)

    don_hang.trang_thai = trang_thai_moi
    don_hang.save(update_fields=['trang_thai'])
    return True
