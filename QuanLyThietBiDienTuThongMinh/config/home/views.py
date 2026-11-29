from django.contrib import messages
from django.contrib.auth.hashers import check_password, make_password
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Count, ProtectedError, Q, Sum
from django.http import Http404
from django.middleware.csrf import rotate_token
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.crypto import constant_time_compare
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .forms import (
    BaoCaoForm, DangNhapForm, HoSoKhachHangForm, LocDonHangKhachForm, PhieuNhapForm,
    SanPhamForm, ThemSanPhamForm,
)
from .middleware import dau_phien
from .models import (
    NGUONG_CANH_BAO_TON, SO_LUONG_TOI_DA, ChiTietDonHang, DanhMuc, DonHang,
    KhachHang, NhaCungCap, PhieuNhap, SanPham, TaiKhoan,
)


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


@require_GET
def trang_chu(request):
    san_pham = SanPham.objects.all()
    sap_het_hang = san_pham.filter(
        so_luong__gt=0,
        so_luong__lt=NGUONG_CANH_BAO_TON,
    )
    het_hang = san_pham.filter(so_luong=0)
    chi_so = san_pham.aggregate(so_ma=Count('id'), tong_ton=Sum('so_luong', default=0))
    return render(request, 'home.html', {
        'chi_so': chi_so,
        'so_danh_muc': DanhMuc.objects.count(),
        'so_sap_het_hang': sap_het_hang.count(),
        'so_het_hang': het_hang.count(),
        'sap_het_hang': sap_het_hang.select_related('danh_muc').order_by('so_luong', 'ma_san_pham')[:6],
        'don_hang': DonHang.objects.select_related('khach_hang')[:5],
        'nguong_canh_bao_ton': NGUONG_CANH_BAO_TON,
    })


@require_GET
def bao_cao(request):
    form = BaoCaoForm(request.GET)
    don_hang = DonHang.objects.all()
    phieu_nhap = PhieuNhap.objects.all()
    if form.is_valid():
        tu_ngay = form.cleaned_data['tu_ngay']
        den_ngay = form.cleaned_data['den_ngay']
        if tu_ngay:
            don_hang = don_hang.filter(ngay_dat__date__gte=tu_ngay)
            phieu_nhap = phieu_nhap.filter(ngay_nhap__date__gte=tu_ngay)
        if den_ngay:
            don_hang = don_hang.filter(ngay_dat__date__lte=den_ngay)
            phieu_nhap = phieu_nhap.filter(ngay_nhap__date__lte=den_ngay)
    else:
        don_hang = don_hang.none()
        phieu_nhap = phieu_nhap.none()

    trang_thai = DonHang.TrangThai
    don_hoan_thanh = don_hang.filter(trang_thai=trang_thai.HOAN_THANH)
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
        so_luong_nhap=Sum('so_luong_nhap', default=0),
    )
    so_luong_da_ban = ChiTietDonHang.objects.filter(don_hang__in=don_hoan_thanh).aggregate(
        tong=Sum('so_luong', default=0),
    )['tong']

    return render(request, 'bao_cao.html', {
        'form': form,
        'thong_ke_don': thong_ke_don,
        'thong_ke_kho': thong_ke_kho,
        'thong_ke_nhap': thong_ke_nhap,
        'so_luong_da_ban': so_luong_da_ban,
        'theo_danh_muc': DanhMuc.objects.annotate(
            so_thiet_bi=Count('sanpham'),
            tong_ton=Sum('sanpham__so_luong', default=0),
        ).order_by('-tong_ton', 'ten_danh_muc'),
        'sap_het_hang': SanPham.objects.filter(
            so_luong__lt=NGUONG_CANH_BAO_TON,
        ).select_related('danh_muc').order_by('so_luong', 'ma_san_pham')[:8],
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

    if tu_khoa:
        san_pham = san_pham.filter(
            Q(ma_san_pham__icontains=tu_khoa)
            | Q(ten_san_pham__icontains=tu_khoa)
            | Q(thuong_hieu__icontains=tu_khoa)
        )
    if danh_muc.isascii() and danh_muc.isdigit() and len(danh_muc) <= 10:
        san_pham = san_pham.filter(danh_muc_id=int(danh_muc))
    muc_ton = {
        'du': (f'Còn hàng (từ {NGUONG_CANH_BAO_TON})', Q(so_luong__gte=NGUONG_CANH_BAO_TON)),
        'thap': (f'Sắp hết hàng (1–{NGUONG_CANH_BAO_TON - 1})', Q(
            so_luong__gt=0,
            so_luong__lt=NGUONG_CANH_BAO_TON,
        )),
        'het': ('Hết hàng', Q(so_luong=0)),
    }
    so_thiet_bi = san_pham.aggregate(
        tat_ca=Count('pk'),
        **{ma: Count('pk', filter=dieu_kien) for ma, (_, dieu_kien) in muc_ton.items()},
    )
    cac_muc_ton = [('', 'Mọi mức tồn', so_thiet_bi['tat_ca'])]
    cac_muc_ton.extend((ma, ten, so_thiet_bi[ma]) for ma, (ten, _) in muc_ton.items())
    if ton in muc_ton:
        san_pham = san_pham.filter(muc_ton[ton][1])
    else:
        ton = ''

    trang = Paginator(san_pham, 12).get_page(request.GET.get('page'))
    return render(request, 'thiet_bi.html', {
        'trang': trang,
        'tu_khoa': tu_khoa,
        'danh_muc_da_chon': danh_muc,
        'danh_muc': DanhMuc.objects.all(),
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
        'phieu_nhap': san_pham.phieunhap_set.select_related('nha_cung_cap')[:5],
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
                'Thiết bị đã có lịch sử nhập kho hoặc đơn hàng. Bạn có thể chuyển sang Ngừng bán.',
            )
            return redirect('home:chi_tiet_thiet_bi', pk=pk)
        messages.success(request, 'Đã xóa thiết bị.')
        return redirect('home:thiet_bi')

    return render(request, 'xoa_thiet_bi.html', {'san_pham': san_pham})


@require_GET
def danh_sach_danh_muc(request):
    return render(request, 'danh_muc.html', {
        'danh_muc': DanhMuc.objects.annotate(so_thiet_bi=Count('sanpham')),
    })


@require_GET
def danh_sach_nha_cung_cap(request):
    nha_cung_cap = NhaCungCap.objects.annotate(so_thiet_bi=Count('sanpham'))
    return render(request, 'nha_cung_cap.html', {'nha_cung_cap': nha_cung_cap})


@require_GET
def danh_sach_phieu_nhap(request):
    phieu_nhap = PhieuNhap.objects.select_related('san_pham', 'nha_cung_cap')
    return render(request, 'nhap_kho.html', {
        'trang': Paginator(phieu_nhap, 15).get_page(request.GET.get('page')),
    })


@require_http_methods(['GET', 'POST'])
def them_phieu_nhap(request):
    form = PhieuNhapForm(
        request.POST if request.method == 'POST' else None,
        initial={'san_pham': request.GET.get('thiet_bi')},
    )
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
                messages.success(request, 'Đã lưu phiếu nhập và cập nhật tồn kho.')
                return redirect('home:nhap_kho')

    return render(request, 'bieu_mau.html', {
        'form': form,
        'tieu_de': 'Nhập kho',
        'quay_lai': 'home:nhap_kho',
        'nhan_luu': 'Lưu phiếu nhập',
    })


@require_GET
def danh_sach_khach_hang(request):
    khach_hang = KhachHang.objects.order_by('ho_ten', 'pk')
    return render(request, 'khach_hang.html', {'khach_hang': khach_hang})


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
        return render(request, 'don_hang.html', {'trang': Paginator(don_hang, 15).get_page(trang)})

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


@require_GET
def chi_tiet_don_hang(request, pk):
    don_hang = get_object_or_404(_don_hang_duoc_xem(request.tai_khoan), pk=pk)
    chi_tiet = ChiTietDonHang.objects.filter(don_hang=don_hang).select_related('san_pham').order_by('pk')
    return render(request, 'chi_tiet_don_hang.html', {'don': don_hang, 'chi_tiet': chi_tiet})
