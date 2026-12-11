import re
from datetime import date, datetime, time, timedelta

from django import forms
from django.utils import timezone

from .models import (
    SO_LUONG_TOI_DA, DanhMuc, DonHang, KhachHang, NhaCungCap, PhieuNhap, SanPham, TaiKhoan,
)


class BieuMauBootstrap:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs['class'] = 'form-check-input'
            elif isinstance(widget, forms.Select):
                widget.attrs['class'] = 'form-select'
            else:
                widget.attrs['class'] = 'form-control'
            if isinstance(widget, forms.Textarea):
                widget.attrs['rows'] = 3


class DangNhapForm(BieuMauBootstrap, forms.Form):
    ten_dang_nhap = forms.CharField(
        label='Tên đăng nhập', max_length=80,
        widget=forms.TextInput(attrs={'autocomplete': 'username', 'autofocus': True}),
    )
    mat_khau = forms.CharField(
        label='Mật khẩu', strip=False, max_length=256,
        widget=forms.PasswordInput(attrs={'autocomplete': 'current-password'}),
    )


class TaiKhoanNoiBoForm(BieuMauBootstrap, forms.ModelForm):
    vai_tro = forms.ChoiceField(label='Vai trò', choices=[
        ('admin', 'Admin'), ('nhan_vien', 'Nhân viên'),
    ])
    mat_khau = forms.CharField(
        label='Mật khẩu', required=False, min_length=8, max_length=128, strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        help_text='Tối thiểu 8 ký tự. Để trống khi không đổi mật khẩu.',
    )

    class Meta:
        model = TaiKhoan
        fields = ['ten_dang_nhap', 'vai_tro', 'hoat_dong']
        labels = {'ten_dang_nhap': 'Tên đăng nhập', 'hoat_dong': 'Đang hoạt động'}

    def clean_mat_khau(self):
        mat_khau = self.cleaned_data['mat_khau']
        if not self.instance.pk and not mat_khau:
            raise forms.ValidationError('Hãy nhập mật khẩu cho tài khoản mới.')
        return mat_khau


class LocDonHangKhachForm(BieuMauBootstrap, forms.Form):
    ma_don = forms.IntegerField(
        label='Mã đơn', min_value=1, max_value=2_147_483_647, required=False,
        widget=forms.NumberInput(attrs={'placeholder': 'Ví dụ 123', 'inputmode': 'numeric'}),
    )
    trang_thai = forms.ChoiceField(
        label='Trạng thái', required=False,
        choices=[('', 'Tất cả'), *DonHang.TrangThai.choices],
    )


class KhoangNgayForm(BieuMauBootstrap, forms.Form):
    tu_ngay = forms.DateField(
        label='Từ ngày', required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    den_ngay = forms.DateField(
        label='Đến ngày', required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
    )

    def clean(self):
        cleaned_data = super().clean()
        tu_ngay = cleaned_data.get('tu_ngay')
        den_ngay = cleaned_data.get('den_ngay')
        if tu_ngay and den_ngay and tu_ngay > den_ngay:
            self.add_error('den_ngay', 'Ngày kết thúc phải bằng hoặc sau ngày bắt đầu.')
        return cleaned_data

    def loc_theo_ngay(self, queryset, truong_ngay):
        if not self.is_valid():
            return queryset.none()

        tu_ngay = self.cleaned_data['tu_ngay']
        den_ngay = self.cleaned_data['den_ngay']
        if tu_ngay and tu_ngay > date.min:
            bat_dau = timezone.make_aware(datetime.combine(tu_ngay, time.min))
            queryset = queryset.filter(**{f'{truong_ngay}__gte': bat_dau})
        if den_ngay and den_ngay < date.max:
            ket_thuc = timezone.make_aware(datetime.combine(den_ngay + timedelta(days=1), time.min))
            queryset = queryset.filter(**{f'{truong_ngay}__lt': ket_thuc})
        if tu_ngay or den_ngay:
            queryset = queryset.filter(**{f'{truong_ngay}__isnull': False})
        return queryset


class LocPhieuXuatForm(KhoangNgayForm):
    field_order = ['ma_don', 'trang_thai', 'thiet_bi', 'tu_ngay', 'den_ngay']
    ma_don = forms.IntegerField(
        label='Mã phiếu', min_value=1, max_value=2_147_483_647, required=False,
        widget=forms.NumberInput(attrs={'placeholder': 'Ví dụ 123', 'inputmode': 'numeric'}),
    )
    trang_thai = forms.ChoiceField(
        label='Trạng thái', required=False,
        choices=[('', 'Tất cả'), *DonHang.NHAN_TRANG_THAI_XUAT.items()],
    )
    thiet_bi = forms.ModelChoiceField(
        label='Thiết bị', required=False, empty_label='Tất cả thiết bị', queryset=SanPham.objects.all(),
    )


class ThemDonHangForm(BieuMauBootstrap, forms.ModelForm):
    khach_hang = forms.ModelChoiceField(
        label='Khách hàng nhận thiết bị', queryset=KhachHang.objects.order_by('ho_ten', 'pk'),
    )

    class Meta:
        model = DonHang
        fields = ['khach_hang', 'dia_chi_giao', 'ghi_chu']
        labels = {'dia_chi_giao': 'Địa chỉ giao', 'ghi_chu': 'Ghi chú nội bộ'}
        help_texts = {'dia_chi_giao': 'Để trống để dùng địa chỉ trong hồ sơ khách hàng.'}


class DongDonHangForm(BieuMauBootstrap, forms.Form):
    san_pham = forms.ModelChoiceField(
        label='Thiết bị', queryset=SanPham.objects.filter(trang_thai=SanPham.TrangThai.DANG_BAN),
    )
    so_luong = forms.IntegerField(label='Số lượng', min_value=1, max_value=SO_LUONG_TOI_DA)


DongDonHangFormSet = forms.formset_factory(
    DongDonHangForm, min_num=1, max_num=20, extra=0, validate_min=True, validate_max=True,
    absolute_max=20,
)


class LocPhieuNhapForm(KhoangNgayForm):
    nha_cung_cap = forms.ModelChoiceField(
        label='Nhà cung cấp', queryset=NhaCungCap.objects.all(),
        required=False, empty_label='Tất cả nhà cung cấp',
    )


class HoSoKhachHangForm(BieuMauBootstrap, forms.ModelForm):
    class Meta:
        model = KhachHang
        fields = ['ho_ten', 'so_dien_thoai', 'email', 'dia_chi']
        labels = {
            'ho_ten': 'Họ và tên',
            'so_dien_thoai': 'Số điện thoại',
            'email': 'Email',
            'dia_chi': 'Địa chỉ liên hệ',
        }
        widgets = {
            'ho_ten': forms.TextInput(attrs={'autocomplete': 'name'}),
            'so_dien_thoai': forms.TextInput(attrs={'autocomplete': 'tel', 'inputmode': 'tel'}),
            'email': forms.EmailInput(attrs={'autocomplete': 'email'}),
            'dia_chi': forms.Textarea(attrs={'autocomplete': 'street-address'}),
        }
        error_messages = {'email': {'unique': 'Email này đã được sử dụng.'}}


class DanhMucForm(BieuMauBootstrap, forms.ModelForm):
    class Meta:
        model = DanhMuc
        fields = ['ten_danh_muc', 'mo_ta']


class NhaCungCapForm(BieuMauBootstrap, forms.ModelForm):
    class Meta:
        model = NhaCungCap
        fields = ['ten_nha_cung_cap', 'so_dien_thoai', 'email', 'dia_chi']
        labels = {
            'ten_nha_cung_cap': 'Tên nhà cung cấp',
            'so_dien_thoai': 'Số điện thoại',
            'dia_chi': 'Địa chỉ',
        }


class KhachHangForm(HoSoKhachHangForm):
    pass


class SanPhamForm(BieuMauBootstrap, forms.ModelForm):
    class Meta:
        model = SanPham
        fields = [
            'ma_san_pham', 'ten_san_pham', 'danh_muc', 'nha_cung_cap',
            'thuong_hieu', 'gia', 'trang_thai', 'anh_dai_dien',
            'mo_ta', 'thong_so_ky_thuat',
        ]
        help_texts = {'anh_dai_dien': 'Ví dụ: images/products/camera_wifi.jpg'}

    def clean_anh_dai_dien(self):
        value = self.cleaned_data['anh_dai_dien']
        if value and not re.fullmatch(
            r'images/products/[\w-]+(?:/[\w-]+)*\.[A-Za-z0-9]+', value,
        ):
            raise forms.ValidationError('Nhập đường dẫn ảnh trong thư mục images/products/.')
        return value


class ThemSanPhamForm(SanPhamForm):
    class Meta(SanPhamForm.Meta):
        fields = SanPhamForm.Meta.fields + ['so_luong']


class PhieuNhapForm(BieuMauBootstrap, forms.ModelForm):
    class Meta:
        model = PhieuNhap
        fields = ['san_pham', 'nha_cung_cap', 'so_luong_nhap', 'gia_nhap', 'ghi_chu']
