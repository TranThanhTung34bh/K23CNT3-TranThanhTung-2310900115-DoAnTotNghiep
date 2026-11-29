import re

from django import forms

from .models import DonHang, KhachHang, PhieuNhap, SanPham


class BieuMauBootstrap:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            widget.attrs['class'] = 'form-select' if isinstance(widget, forms.Select) else 'form-control'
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


class LocDonHangKhachForm(BieuMauBootstrap, forms.Form):
    ma_don = forms.IntegerField(
        label='Mã đơn', min_value=1, max_value=2_147_483_647, required=False,
        widget=forms.NumberInput(attrs={'placeholder': 'Ví dụ 123', 'inputmode': 'numeric'}),
    )
    trang_thai = forms.ChoiceField(
        label='Trạng thái', required=False,
        choices=[('', 'Tất cả'), *DonHang.TrangThai.choices],
    )


class BaoCaoForm(BieuMauBootstrap, forms.Form):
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
