import csv
from collections import Counter
from datetime import timedelta
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.hashers import check_password, make_password
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Count, F, ProtectedError, Q, Sum
from django.http import Http404, HttpResponse
from django.middleware.csrf import rotate_token
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.crypto import constant_time_compare
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .ban_hang import luu_don_hang, xu_ly_don_hang
from .forms import (
    DangNhapForm, DanhMucForm, DongDonHangFormSet, HoSoKhachHangForm, KhachHangForm, KhoangNgayForm,
    LocDonHangKhachForm, LocPhieuNhapForm, LocPhieuXuatForm, NhaCungCapForm, PhieuNhapForm, SanPhamForm,
    TaiKhoanNoiBoForm, ThemDonHangForm, ThemSanPhamForm,
)
from .middleware import dau_phien
from .models import (
    NGUONG_CANH_BAO_TON, SO_LUONG_TOI_DA, ChiTietDonHang, DanhMuc, DonHang,
    KhachHang, NhaCungCap, PhieuNhap, SanPham, TaiKhoan,
)


def _o_csv(gia_tri):
    if isinstance(gia_tri, str) and (
        gia_tri.startswith(('\t', '\r', '\n'))
        or gia_tri.lstrip().startswith(('=', '+', '-', '@', '＝', '＋', '－', '＠'))
    ):
        return "'" + gia_tri
    if isinstance(gia_tri, Decimal):
        return format(gia_tri, 'f')
    return gia_tri


def _xuat_csv(ten_tep, tieu_de, cac_dong):
    response = HttpResponse('\ufeff', content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="{ten_tep}.csv"'
    response['Cache-Control'] = 'private, no-store'
    writer = csv.writer(response)
    writer.writerow(tieu_de)
    for dong in cac_dong:
        writer.writerow(_o_csv(gia_tri) for gia_tri in dong)
    return response


def _xac_thuc_tai_khoan(tai_khoan, mat_khau):
    if tai_khoan is None:
        make_password(mat_khau)
        return None
    if not tai_khoan.con_mat_khau_mau_cu or not constant_time_compare(
        mat_khau, tai_khoan.mat_khau_hash,
    ):
        return tai_khoan if check_password(mat_khau, tai_khoan.mat_khau_hash) else None

    with transaction.atomic():
        hien_tai = TaiKhoan.duoc_dang_nhap().select_for_update().filter(
            pk=tai_khoan.pk, ten_dang_nhap=tai_khoan.ten_dang_nhap,
        ).first()
        if hien_tai is None:
            return None
        if hien_tai.con_mat_khau_mau_cu and constant_time_compare(mat_khau, hien_tai.mat_khau_hash):
            hien_tai.mat_khau_hash = make_password(mat_khau)
            hien_tai.save(update_fields=['mat_khau_hash'])
        elif not check_password(mat_khau, hien_tai.mat_khau_hash):
            return None
        return hien_tai


@require_http_methods(['GET', 'POST'])
def dang_nhap(request):
    form = DangNhapForm(request.POST if request.method == 'POST' else None)
    if form.is_valid():
        tai_khoan = TaiKhoan.duoc_dang_nhap().filter(
            ten_dang_nhap=form.cleaned_data['ten_dang_nhap'],
        ).first()
        tai_khoan = _xac_thuc_tai_khoan(tai_khoan, form.cleaned_data['mat_khau'])

        if tai_khoan is not None:
            request.session.flush()
            request.session['tai_khoan_id'] = tai_khoan.pk
            request.session['dau_phien'] = dau_phien(tai_khoan)
            rotate_token(request)
            return redirect('home:don_hang' if tai_khoan.la_khach_hang else 'home:trang_chu')

        form.add_error(None, 'Tên đăng nhập hoặc mật khẩu không đúng.')

    return render(request, 'dang_nhap.html', {'form': form})


@require_POST
def dang_xuat(request):
    request.session.flush()
    return redirect('home:dang_nhap')


def _yeu_cau_admin(request):
    if request.tai_khoan.vai_tro != 'admin':
        raise PermissionDenied


@require_GET
def danh_sach_tai_khoan(request):
    _yeu_cau_admin(request)
    tai_khoan = TaiKhoan.objects.filter(vai_tro__in=TaiKhoan.VAI_TRO_NOI_BO).order_by('ten_dang_nhap')
    return render(request, 'tai_khoan.html', {'tai_khoan': tai_khoan})


@require_http_methods(['GET', 'POST'])
def sua_tai_khoan(request, pk=None):
    _yeu_cau_admin(request)
    tai_khoan = get_object_or_404(
        TaiKhoan, pk=pk, vai_tro__in=TaiKhoan.VAI_TRO_NOI_BO,
    ) if pk is not None else None
    form = TaiKhoanNoiBoForm(request.POST if request.method == 'POST' else None, instance=tai_khoan)
    if form.is_valid():
        if tai_khoan and tai_khoan.pk == request.tai_khoan.pk and (
            form.cleaned_data['vai_tro'] != 'admin' or not form.cleaned_data['hoat_dong']
        ):
            form.add_error(None, 'Bạn không thể tự khóa hoặc bỏ quyền admin của chính mình.')
        else:
            try:
                with transaction.atomic():
                    mat_khau = form.cleaned_data['mat_khau']
                    tai_khoan = form.save(commit=False)
                    if pk is None:
                        tai_khoan.mat_khau_hash = make_password(mat_khau)
                        tai_khoan.save()
                    else:
                        hien_tai = get_object_or_404(
                            TaiKhoan.objects.select_for_update(), pk=pk,
                            vai_tro__in=TaiKhoan.VAI_TRO_NOI_BO,
                        )
                        truong_cap_nhat = ['ten_dang_nhap', 'vai_tro', 'hoat_dong']
                        tai_khoan.mat_khau_hash = hien_tai.mat_khau_hash
                        if not mat_khau and hien_tai.con_mat_khau_mau_cu:
                            mat_khau = hien_tai.mat_khau_hash
                        if mat_khau:
                            tai_khoan.mat_khau_hash = make_password(mat_khau)
                            truong_cap_nhat.append('mat_khau_hash')
                        tai_khoan.save(update_fields=truong_cap_nhat)
            except IntegrityError:
                form.add_error('ten_dang_nhap', 'Tên đăng nhập đã được sử dụng.')
            else:
                if tai_khoan.pk == request.tai_khoan.pk:
                    request.session['dau_phien'] = dau_phien(tai_khoan)
                messages.success(request, 'Đã lưu tài khoản.')
                return redirect('home:tai_khoan')
    return render(request, 'bieu_mau.html', {
        'form': form,
        'tieu_de': 'Sửa tài khoản' if pk is not None else 'Thêm tài khoản',
        'quay_lai': 'home:tai_khoan',
        'nhan_luu': 'Lưu tài khoản',
    })


@require_GET
def trang_chu(request):
    san_pham = SanPham.objects.all()
    don_hang = DonHang.objects.all()
    phieu_nhap = PhieuNhap.objects.filter(so_luong_nhap__isnull=False)
    canh_bao = Q(
        so_luong__gt=0,
        so_luong__lt=NGUONG_CANH_BAO_TON,
    )
    chi_so = san_pham.aggregate(
        so_ma=Count('id'), tong_ton=Sum('so_luong', default=0),
        so_sap_het=Count('pk', filter=canh_bao), so_het=Count('pk', filter=Q(so_luong=0)),
    )
    chi_so_don = don_hang.aggregate(
        cho_xac_nhan=Count('pk', filter=Q(trang_thai=DonHang.TrangThai.CHO_XAC_NHAN)),
        da_xuat=Count('pk', filter=Q(trang_thai=DonHang.TrangThai.HOAN_THANH)),
    )
    chi_so_nhap = phieu_nhap.aggregate(so_phieu=Count('pk'), so_da_nhap=Sum('so_luong_nhap', default=0))
    return render(request, 'home.html', {
        'chi_so': chi_so,
        'chi_so_don': chi_so_don,
        'chi_so_nhap': chi_so_nhap,
        'so_sap_het_hang': chi_so['so_sap_het'],
        'so_het_hang': chi_so['so_het'],
        'canh_bao_ton': san_pham.filter(
            so_luong__lt=NGUONG_CANH_BAO_TON,
        ).order_by('so_luong', 'ma_san_pham')[:6],
        'don_hang': don_hang.select_related('khach_hang')[:5],
        'phieu_nhap': phieu_nhap.select_related('san_pham', 'nha_cung_cap')[:5],
    })


@require_GET
def bao_cao(request):
    form = KhoangNgayForm(request.GET)
    ky_hop_le = form.is_valid()
    don_hang = form.loc_theo_ngay(DonHang.objects.all(), 'ngay_dat')
    phieu_nhap = form.loc_theo_ngay(
        PhieuNhap.objects.filter(so_luong_nhap__isnull=False), 'ngay_nhap',
    )
    trang_thai = DonHang.TrangThai
    don_hoan_thanh = don_hang.filter(trang_thai=trang_thai.HOAN_THANH)
    hang_da_ban = ChiTietDonHang.objects.filter(don_hang__in=don_hoan_thanh)
    ban_theo_thiet_bi = hang_da_ban.values(
        'san_pham_id', 'san_pham__ma_san_pham', 'san_pham__ten_san_pham',
    ).annotate(
        so_da_ban=Sum('so_luong'),
        thanh_tien=Sum(F('so_luong') * F('don_gia')),
    ).order_by('-so_da_ban', 'san_pham__ma_san_pham', 'san_pham_id')
    nhap_theo_nha_cung_cap = phieu_nhap.values(
        'nha_cung_cap_id', 'nha_cung_cap__ten_nha_cung_cap',
    ).annotate(
        so_phieu=Count('pk'),
        so_da_nhap=Sum('so_luong_nhap'),
        thanh_tien=Sum(F('so_luong_nhap') * F('gia_nhap')),
    ).order_by('-thanh_tien', 'nha_cung_cap__ten_nha_cung_cap', 'nha_cung_cap_id')

    loai_xuat = request.GET.get('xuat')
    if ky_hop_le and loai_xuat in {'ban-hang', 'xuat-kho'}:
        if loai_xuat == 'ban-hang':
            ten_tep, nhan_so_luong = 'ban-hang-theo-thiet-bi', 'Số lượng bán'
        else:
            ten_tep, nhan_so_luong = 'xuat-kho-theo-thiet-bi', 'Số lượng xuất'
        return _xuat_csv(
            ten_tep,
            ('Mã thiết bị', 'Tên thiết bị', nhan_so_luong, 'Tiền hàng (VND)'),
            ban_theo_thiet_bi.values_list(
                'san_pham__ma_san_pham', 'san_pham__ten_san_pham', 'so_da_ban', 'thanh_tien',
            ).iterator(),
        )
    if ky_hop_le and loai_xuat == 'nhap-hang':
        return _xuat_csv(
            'nhap-hang-theo-nha-cung-cap',
            ('Mã nhà cung cấp', 'Nhà cung cấp', 'Số phiếu nhập', 'Số lượng nhập', 'Tiền hàng nhập (VND)'),
            nhap_theo_nha_cung_cap.values_list(
                'nha_cung_cap_id', 'nha_cung_cap__ten_nha_cung_cap',
                'so_phieu', 'so_da_nhap', 'thanh_tien',
            ).iterator(),
        )

    thong_ke_don = don_hang.aggregate(
        tong_don=Count('pk'),
        cho_xac_nhan=Count('pk', filter=Q(trang_thai=trang_thai.CHO_XAC_NHAN)),
        hoan_thanh=Count('pk', filter=Q(trang_thai=trang_thai.HOAN_THANH)),
        da_huy=Count('pk', filter=Q(trang_thai=trang_thai.DA_HUY)),
        doanh_thu=Sum('tong_tien', filter=Q(trang_thai=trang_thai.HOAN_THANH), default=0),
    )
    thong_ke_kho = SanPham.objects.aggregate(
        tong_thiet_bi=Count('pk'),
        tong_ton=Sum('so_luong', default=0),
        sap_het=Count(
            'pk',
            filter=Q(so_luong__gt=0, so_luong__lt=NGUONG_CANH_BAO_TON),
        ),
        het_hang=Count('pk', filter=Q(so_luong=0)),
    )
    thong_ke_nhap = phieu_nhap.aggregate(
        so_phieu=Count('pk'),
        so_da_nhap=Sum('so_luong_nhap', default=0),
        thanh_tien=Sum(F('so_luong_nhap') * F('gia_nhap'), default=0),
    )
    so_luong_da_ban = hang_da_ban.aggregate(tong=Sum('so_luong', default=0))['tong']
    trang_thai_don = [
        (DonHang.NHAN_TRANG_THAI_XUAT[ma], thong_ke_don[ma], lop_mau)
        for ma, lop_mau in (
            (trang_thai.HOAN_THANH, 'is-complete'),
            (trang_thai.CHO_XAC_NHAN, 'is-pending'),
            (trang_thai.DA_HUY, 'is-cancelled'),
        )
    ]
    so_don_khac = thong_ke_don['tong_don'] - sum(so_luong for _, so_luong, _ in trang_thai_don)
    if so_don_khac:
        trang_thai_don.append(('Trạng thái khác', so_don_khac, 'is-other'))
    hom_nay = timezone.localdate()

    return render(request, 'bao_cao.html', {
        'form': form,
        'ky_bao_cao': form.cleaned_data if ky_hop_le else {},
        'hom_nay': hom_nay,
        'ky_nhanh': [(so_ngay, hom_nay - timedelta(days=so_ngay - 1)) for so_ngay in (7, 30)],
        'thong_ke_don': thong_ke_don,
        'trang_thai_don': trang_thai_don,
        'thong_ke_kho': thong_ke_kho,
        'thong_ke_nhap': thong_ke_nhap,
        'so_luong_da_ban': so_luong_da_ban,
        'ban_theo_thiet_bi': list(ban_theo_thiet_bi[:10]),
        'nhap_theo_nha_cung_cap': nhap_theo_nha_cung_cap[:10],
        'theo_danh_muc': DanhMuc.objects.annotate(
            so_thiet_bi=Count('sanpham'),
            tong_ton=Sum('sanpham__so_luong', default=0),
        ).order_by('-tong_ton', 'ten_danh_muc'),
        'sap_het_hang': SanPham.objects.filter(
            so_luong__lt=NGUONG_CANH_BAO_TON,
        ).order_by('so_luong', 'ma_san_pham')[:8],
        'phieu_nhap_gan_day': phieu_nhap.select_related(
            'san_pham', 'nha_cung_cap',
        )[:5],
        'nguong_canh_bao_ton': NGUONG_CANH_BAO_TON,
    })


@require_GET
def danh_sach_thiet_bi(request):
    san_pham = SanPham.objects.select_related('danh_muc', 'nha_cung_cap')
    tu_khoa = request.GET.get('q', '').strip()[:180]
    danh_muc = request.GET.get('danh_muc', '')
    ton = request.GET.get('ton', '')
    nha_cung_cap = request.GET.get('nha_cung_cap', '')
    trang_thai = request.GET.get('trang_thai', '')
    sap_xep = request.GET.get('sap_xep', '')

    if tu_khoa:
        san_pham = san_pham.filter(
            Q(ma_san_pham__icontains=tu_khoa)
            | Q(ten_san_pham__icontains=tu_khoa)
            | Q(thuong_hieu__icontains=tu_khoa)
        )
    if danh_muc.isascii() and danh_muc.isdigit() and len(danh_muc) <= 10:
        san_pham = san_pham.filter(danh_muc_id=int(danh_muc))
    else:
        danh_muc = ''
    if nha_cung_cap.isascii() and nha_cung_cap.isdigit() and len(nha_cung_cap) <= 10:
        san_pham = san_pham.filter(nha_cung_cap_id=int(nha_cung_cap))
    else:
        nha_cung_cap = ''
    if trang_thai in SanPham.TrangThai.values:
        san_pham = san_pham.filter(trang_thai=trang_thai)
    else:
        trang_thai = ''
    muc_ton = {
        'du': (f'Còn hàng (từ {NGUONG_CANH_BAO_TON})', Q(so_luong__gte=NGUONG_CANH_BAO_TON)),
        'thap': (f'Sắp hết hàng (1–{NGUONG_CANH_BAO_TON - 1})', Q(
            so_luong__gt=0,
            so_luong__lt=NGUONG_CANH_BAO_TON,
        )),
        'het': ('Hết hàng', Q(so_luong=0)),
        'canh_bao': ('Sắp hết hoặc hết hàng', Q(so_luong__lt=NGUONG_CANH_BAO_TON)),
    }
    san_pham_chua_loc_ton = san_pham
    if ton in muc_ton:
        san_pham = san_pham.filter(muc_ton[ton][1])
    else:
        ton = ''

    cach_sap_xep = {
        'gia_tang': ('Giá tăng dần', 'gia'),
        'gia_giam': ('Giá giảm dần', '-gia'),
        'ton_tang': ('Tồn kho tăng dần', 'so_luong'),
        'ton_giam': ('Tồn kho giảm dần', '-so_luong'),
    }
    if sap_xep in cach_sap_xep:
        san_pham = san_pham.order_by(cach_sap_xep[sap_xep][1], 'pk')
    else:
        sap_xep = ''

    if request.GET.get('xuat') == 'csv':
        return _xuat_csv(
            'ton-kho-thiet-bi',
            (
                'Mã thiết bị', 'Tên thiết bị', 'Danh mục', 'Nhà cung cấp', 'Thương hiệu',
                'Giá bán (VND)', 'Tồn kho', 'Tình trạng tồn kho', 'Trạng thái kinh doanh',
            ),
            (
                (
                    sp.ma_san_pham, sp.ten_san_pham, sp.danh_muc.ten_danh_muc,
                    sp.nha_cung_cap.ten_nha_cung_cap if sp.nha_cung_cap else '',
                    sp.thuong_hieu, sp.gia, sp.so_luong, sp.trang_thai_ton_kho,
                    sp.get_trang_thai_display(),
                )
                for sp in san_pham.iterator()
            ),
        )

    so_thiet_bi = san_pham_chua_loc_ton.aggregate(
        tat_ca=Count('pk'),
        **{ma: Count('pk', filter=dieu_kien) for ma, (_, dieu_kien) in muc_ton.items()},
    )
    cac_muc_ton = [('', 'Mọi mức tồn', so_thiet_bi['tat_ca'])]
    cac_muc_ton.extend((ma, ten, so_thiet_bi[ma]) for ma, (ten, _) in muc_ton.items())
    trang = Paginator(san_pham, 12).get_page(request.GET.get('page'))
    return render(request, 'thiet_bi.html', {
        'trang': trang,
        'tu_khoa': tu_khoa,
        'danh_muc_da_chon': danh_muc,
        'danh_muc': DanhMuc.objects.all(),
        'nha_cung_cap': NhaCungCap.objects.all(),
        'nha_cung_cap_da_chon': nha_cung_cap,
        'trang_thai_da_chon': trang_thai,
        'cac_trang_thai': SanPham.TrangThai.choices,
        'sap_xep': sap_xep,
        'cac_cach_sap_xep': [(ma, chi_tiet[0]) for ma, chi_tiet in cach_sap_xep.items()],
        'ton': ton,
        'cac_muc_ton': cac_muc_ton,
        'nguong_canh_bao_ton': NGUONG_CANH_BAO_TON,
    })


@require_GET
def chi_tiet_thiet_bi(request, pk):
    san_pham = get_object_or_404(
        SanPham.objects.select_related('danh_muc', 'nha_cung_cap'), pk=pk,
    )
    return render(request, 'chi_tiet_thiet_bi.html', {
        'san_pham': san_pham,
        'anh_san_pham': san_pham.anhsanpham_set.order_by('pk'),
        'phieu_nhap': san_pham.phieunhap_set.filter(
            so_luong_nhap__isnull=False,
        ).select_related('nha_cung_cap')[:5],
        'phieu_xuat': DonHang.objects.filter(
            trang_thai=DonHang.TrangThai.HOAN_THANH, chitietdonhang__san_pham=san_pham,
        ).annotate(so_luong_xuat=Sum('chitietdonhang__so_luong')).select_related('khach_hang').order_by(
            '-ngay_dat', '-pk',
        )[:5],
    })


@require_http_methods(['GET', 'POST'])
def them_thiet_bi(request):
    form = ThemSanPhamForm(request.POST if request.method == 'POST' else None)
    if form.is_valid():
        try:
            san_pham = form.save()
        except IntegrityError:
            form.add_error(None, 'Dữ liệu vừa thay đổi. Hãy kiểm tra mã thiết bị và danh mục đã chọn.')
        else:
            messages.success(request, 'Đã thêm thiết bị.')
            return redirect('home:chi_tiet_thiet_bi', pk=san_pham.pk)

    return render(request, 'bieu_mau.html', {
        'form': form,
        'tieu_de': 'Thêm thiết bị',
        'quay_lai': 'home:thiet_bi',
        'nhan_luu': 'Lưu thiết bị',
    })


@require_http_methods(['GET', 'POST'])
def sua_thiet_bi(request, pk):
    san_pham = get_object_or_404(SanPham, pk=pk)
    form = SanPhamForm(request.POST if request.method == 'POST' else None, instance=san_pham)
    if form.is_valid():
        try:
            if not SanPham.objects.filter(pk=pk).update(**form.cleaned_data):
                raise Http404
        except IntegrityError:
            form.add_error(None, 'Dữ liệu vừa thay đổi. Hãy kiểm tra mã thiết bị và danh mục đã chọn.')
        else:
            messages.success(request, 'Đã cập nhật thiết bị.')
            return redirect('home:chi_tiet_thiet_bi', pk=pk)

    return render(request, 'bieu_mau.html', {
        'form': form,
        'tieu_de': 'Sửa thiết bị',
        'quay_lai': 'home:chi_tiet_thiet_bi',
        'ma_quay_lai': pk,
        'nhan_luu': 'Lưu thay đổi',
    })


@require_http_methods(['GET', 'POST'])
def xoa_thiet_bi(request, pk):
    san_pham = get_object_or_404(SanPham, pk=pk)
    if request.method == 'POST':
        try:
            san_pham.delete()
        except (ProtectedError, IntegrityError):
            messages.error(
                request,
                'Thiết bị đã có lịch sử nhập hoặc xuất kho. Bạn có thể chuyển sang Ngừng xuất.',
            )
            return redirect('home:chi_tiet_thiet_bi', pk=pk)
        messages.success(request, 'Đã xóa thiết bị.')
        return redirect('home:thiet_bi')

    return render(request, 'xoa_thiet_bi.html', {'san_pham': san_pham})


@require_GET
def danh_sach_danh_muc(request):
    tu_khoa = request.GET.get('q', '').strip()[:120]
    return render(request, 'danh_muc.html', {
        'danh_muc': DanhMuc.objects.filter(
            ten_danh_muc__icontains=tu_khoa,
        ).annotate(so_thiet_bi=Count('sanpham')),
        'tu_khoa': tu_khoa,
    })


@require_GET
def danh_sach_nha_cung_cap(request):
    tu_khoa = request.GET.get('q', '').strip()[:150]
    nha_cung_cap = NhaCungCap.objects.filter(
        Q(ten_nha_cung_cap__icontains=tu_khoa) | Q(so_dien_thoai__icontains=tu_khoa),
    ).annotate(so_thiet_bi=Count('sanpham'))
    return render(request, 'nha_cung_cap.html', {'nha_cung_cap': nha_cung_cap, 'tu_khoa': tu_khoa})


@require_http_methods(['GET', 'POST'])
def sua_danh_ba(request, loai, pk=None):
    cac_loai = {
        'danh-muc': (DanhMuc, DanhMucForm, 'danh mục', 'home:danh_muc'),
        'nha-cung-cap': (NhaCungCap, NhaCungCapForm, 'nhà cung cấp', 'home:nha_cung_cap'),
        'khach-hang': (KhachHang, KhachHangForm, 'khách hàng', 'home:khach_hang'),
    }
    if loai not in cac_loai:
        raise Http404
    model, lop_form, ten, quay_lai = cac_loai[loai]
    doi_tuong = get_object_or_404(model, pk=pk) if pk is not None else None
    form = lop_form(request.POST if request.method == 'POST' else None, instance=doi_tuong)
    if form.is_valid():
        try:
            form.save()
        except IntegrityError:
            form.add_error(None, 'Dữ liệu bị trùng hoặc vừa thay đổi. Hãy kiểm tra lại.')
        else:
            messages.success(request, f'Đã lưu {ten}.')
            return redirect(quay_lai)
    return render(request, 'bieu_mau.html', {
        'form': form,
        'tieu_de': f'{"Sửa" if pk is not None else "Thêm"} {ten}',
        'quay_lai': quay_lai,
        'nhan_luu': 'Lưu thông tin',
    })


@require_GET
def danh_sach_phieu_nhap(request):
    form = LocPhieuNhapForm(request.GET)
    phieu_nhap = form.loc_theo_ngay(
        PhieuNhap.objects.filter(so_luong_nhap__isnull=False).select_related('san_pham', 'nha_cung_cap'),
        'ngay_nhap',
    )
    if form.is_valid() and form.cleaned_data['nha_cung_cap']:
        phieu_nhap = phieu_nhap.filter(nha_cung_cap=form.cleaned_data['nha_cung_cap'])

    tu_khoa = request.GET.get('q', '').strip()[:180]
    if tu_khoa:
        dieu_kien = (
            Q(san_pham__ma_san_pham__icontains=tu_khoa)
            | Q(san_pham__ten_san_pham__icontains=tu_khoa)
            | Q(nha_cung_cap__ten_nha_cung_cap__icontains=tu_khoa)
        )
        if len(tu_khoa) <= 10 and tu_khoa.isascii() and tu_khoa.isdecimal():
            dieu_kien |= Q(pk=int(tu_khoa))
        phieu_nhap = phieu_nhap.filter(dieu_kien)
    return render(request, 'nhap_kho.html', {
        'form': form,
        'trang': Paginator(phieu_nhap, 15).get_page(request.GET.get('page')),
        'tu_khoa': tu_khoa,
    })


@require_GET
def chi_tiet_phieu_nhap(request, pk):
    phieu = get_object_or_404(
        PhieuNhap.objects.filter(so_luong_nhap__isnull=False).select_related('san_pham', 'nha_cung_cap'),
        pk=pk,
    )
    return render(request, 'chi_tiet_phieu_nhap.html', {'phieu': phieu})


@require_http_methods(['GET', 'POST'])
def them_phieu_nhap(request):
    thiet_bi = None
    ma_thiet_bi = request.GET.get('thiet_bi', '')
    if (
        request.method == 'GET' and len(ma_thiet_bi) <= 10
        and ma_thiet_bi.isascii() and ma_thiet_bi.isdecimal()
    ):
        thiet_bi = SanPham.objects.only('nha_cung_cap_id').filter(pk=int(ma_thiet_bi)).first()
    du_lieu_dau = {'san_pham': thiet_bi.pk, 'nha_cung_cap': thiet_bi.nha_cung_cap_id} if thiet_bi else None
    form = PhieuNhapForm(request.POST if request.method == 'POST' else None, initial=du_lieu_dau)
    if form.is_valid():
        phieu = form.save(commit=False)
        try:
            with transaction.atomic():
                san_pham = SanPham.objects.select_for_update().get(pk=phieu.san_pham_id)
                so_luong_moi = san_pham.so_luong + phieu.so_luong_nhap
                if so_luong_moi > SO_LUONG_TOI_DA:
                    form.add_error('so_luong_nhap', 'Tổng tồn kho vượt quá giới hạn của MySQL.')
                else:
                    phieu.save()
                    san_pham.so_luong = so_luong_moi
                    san_pham.save(update_fields=['so_luong'])
        except (SanPham.DoesNotExist, IntegrityError):
            form.add_error(None, 'Thiết bị hoặc nhà cung cấp vừa thay đổi. Hãy kiểm tra rồi lưu lại.')
        else:
            if not form.errors:
                messages.success(request, f'Đã lưu phiếu nhập #{phieu.pk} và cập nhật tồn kho.')
                return redirect('home:chi_tiet_phieu_nhap', pk=phieu.pk)

    return render(request, 'bieu_mau.html', {
        'form': form,
        'tieu_de': 'Nhập kho',
        'quay_lai': 'home:nhap_kho',
        'nhan_luu': 'Lưu phiếu nhập',
    })


@require_GET
def danh_sach_khach_hang(request):
    tu_khoa = request.GET.get('q', '').strip()[:120]
    khach_hang = KhachHang.objects.filter(
        Q(ho_ten__icontains=tu_khoa) | Q(so_dien_thoai__icontains=tu_khoa),
    ).order_by('ho_ten', 'pk')
    return render(request, 'khach_hang.html', {'khach_hang': khach_hang, 'tu_khoa': tu_khoa})


def _don_hang_duoc_xem(tai_khoan):
    don_hang = DonHang.objects.select_related('khach_hang')
    if tai_khoan.la_khach_hang:
        don_hang = don_hang.filter(khach_hang_id=tai_khoan.khach_hang_id)
    return don_hang


@require_GET
def danh_sach_don_hang(request):
    tai_khoan = request.tai_khoan
    don_hang = _don_hang_duoc_xem(tai_khoan)
    trang = request.GET.get('page')
    if not tai_khoan.la_khach_hang:
        form = LocPhieuXuatForm(request.GET)
        don_hang = form.loc_theo_ngay(don_hang, 'ngay_dat')
        if form.is_valid():
            if form.cleaned_data['ma_don'] is not None:
                don_hang = don_hang.filter(pk=form.cleaned_data['ma_don'])
            if form.cleaned_data['trang_thai']:
                don_hang = don_hang.filter(trang_thai=form.cleaned_data['trang_thai'])
            if form.cleaned_data['thiet_bi']:
                don_hang = don_hang.filter(chitietdonhang__san_pham=form.cleaned_data['thiet_bi']).distinct()
        return render(request, 'don_hang.html', {
            'trang': Paginator(don_hang, 15).get_page(trang),
            'form': form,
        })

    trang_thai = DonHang.TrangThai
    tom_tat = don_hang.aggregate(
        tong_so=Count('pk'),
        cho_xac_nhan=Count('pk', filter=Q(trang_thai=trang_thai.CHO_XAC_NHAN)),
        hoan_thanh=Count('pk', filter=Q(trang_thai=trang_thai.HOAN_THANH)),
        da_huy=Count('pk', filter=Q(trang_thai=trang_thai.DA_HUY)),
    )
    form = LocDonHangKhachForm(request.GET)
    if form.is_valid():
        if form.cleaned_data['ma_don'] is not None:
            don_hang = don_hang.filter(pk=form.cleaned_data['ma_don'])
        if form.cleaned_data['trang_thai']:
            don_hang = don_hang.filter(trang_thai=form.cleaned_data['trang_thai'])
    else:
        don_hang = don_hang.none()
    return render(request, 'don_hang_cua_toi.html', {
        'trang': Paginator(don_hang, 15).get_page(trang),
        'tom_tat': tom_tat,
        'form': form,
    })


@require_http_methods(['GET', 'POST'])
def ho_so_khach_hang(request):
    if not request.tai_khoan.la_khach_hang:
        raise PermissionDenied

    khach_hang = request.tai_khoan.khach_hang
    form = HoSoKhachHangForm(request.POST if request.method == 'POST' else None, instance=khach_hang)
    if form.is_valid():
        if not form.has_changed():
            return redirect('home:ho_so_khach_hang')
        try:
            with transaction.atomic():
                khach_hang.save(update_fields=form.changed_data)
        except IntegrityError:
            email = khach_hang.email
            if not email or not KhachHang.objects.filter(email=email).exclude(pk=khach_hang.pk).exists():
                raise
            form.add_error('email', HoSoKhachHangForm.Meta.error_messages['email']['unique'])
        else:
            messages.success(request, 'Đã cập nhật thông tin cá nhân.')
            return redirect('home:ho_so_khach_hang')
    return render(request, 'ho_so_khach_hang.html', {'form': form})


@require_http_methods(['GET', 'POST'])
def them_don_hang(request):
    du_lieu = request.POST if request.method == 'POST' else None
    form = ThemDonHangForm(du_lieu)
    dong_hang = DongDonHangFormSet(du_lieu, prefix='thiet-bi')
    ma_thiet_bi = request.GET.get('thiet_bi', '')
    if (
        request.method == 'GET' and len(ma_thiet_bi) <= 10
        and ma_thiet_bi.isascii() and ma_thiet_bi.isdecimal()
    ):
        lua_chon = dong_hang.forms[0].fields['san_pham'].queryset
        thiet_bi = lua_chon.filter(pk=int(ma_thiet_bi), so_luong__gt=0).first()
        if thiet_bi:
            dong_hang.forms[0].initial.update(san_pham=thiet_bi.pk, so_luong=1)
    if request.method == 'POST' and all((form.is_valid(), dong_hang.is_valid())):
        so_luong_theo_ma = Counter()
        for dong in dong_hang.cleaned_data:
            if dong:
                so_luong_theo_ma[dong['san_pham'].pk] += dong['so_luong']
        don_hang = form.save(commit=False)
        try:
            luu_don_hang(don_hang, so_luong_theo_ma)
        except ValidationError as loi:
            form.add_error(None, loi)
        except IntegrityError:
            form.add_error(None, 'Dữ liệu khách hàng hoặc thiết bị đã thay đổi. Hãy kiểm tra rồi lưu lại.')
        else:
            messages.success(request, f'Đã lập phiếu xuất #{don_hang.pk}.')
            return redirect('home:chi_tiet_don_hang', pk=don_hang.pk)

    return render(request, 'them_don_hang.html', {'form': form, 'dong_hang': dong_hang})


@require_POST
def cap_nhat_don_hang(request, pk):
    trang_thai_moi = request.POST.get('trang_thai')
    if trang_thai_moi not in {DonHang.TrangThai.HOAN_THANH, DonHang.TrangThai.DA_HUY}:
        return HttpResponse('Trạng thái phiếu xuất không hợp lệ.', status=400)
    try:
        da_cap_nhat = xu_ly_don_hang(pk, trang_thai_moi)
    except DonHang.DoesNotExist as loi:
        raise Http404 from loi
    except ValidationError as loi:
        messages.error(request, loi.messages[0])
    else:
        if not da_cap_nhat:
            messages.info(request, 'Phiếu xuất đã ở trạng thái này.')
        elif trang_thai_moi == DonHang.TrangThai.HOAN_THANH:
            messages.success(request, 'Đã xác nhận xuất kho và cập nhật tồn.')
        else:
            messages.success(request, 'Đã hủy phiếu xuất.')
    return redirect('home:chi_tiet_don_hang', pk=pk)


@require_GET
def chi_tiet_don_hang(request, pk):
    don_hang = get_object_or_404(_don_hang_duoc_xem(request.tai_khoan), pk=pk)
    chi_tiet = ChiTietDonHang.objects.filter(don_hang=don_hang).select_related('san_pham').order_by('pk')
    return render(request, 'chi_tiet_don_hang.html', {
        'don': don_hang, 'chi_tiet': chi_tiet,
        'co_the_xu_ly': (
            not request.tai_khoan.la_khach_hang
            and don_hang.trang_thai == DonHang.TrangThai.CHO_XAC_NHAN
        ),
    })
