from pathlib import Path, PurePosixPath

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.encoding import filepath_to_uri

SO_LUONG_TOI_DA = 2_147_483_647
NGUONG_CANH_BAO_TON = 5


def _anh_san_pham_url(duong_dan):
    if duong_dan:
        relative = PurePosixPath(duong_dan)
        root = Path(settings.MEDIA_ROOT).resolve()
        try:
            candidate = (root / relative).resolve()
            if (
                relative.parts[:2] == ('images', 'products')
                and candidate.is_relative_to(root / 'images' / 'products')
                and candidate.is_file()
            ):
                return settings.MEDIA_URL + filepath_to_uri(str(relative))
        except (OSError, ValueError):
            pass
    return None


class BangMySQL(models.Model):
    id = models.AutoField(primary_key=True)

    class Meta:
        abstract = True
        managed = False


class DanhMuc(BangMySQL):
    ten_danh_muc = models.CharField('Tên danh mục', max_length=120, unique=True)
    mo_ta = models.CharField('Mô tả', max_length=255, blank=True, null=True)

    class Meta(BangMySQL.Meta):
        db_table = 'danh_muc'
        ordering = ['ten_danh_muc', 'pk']

    def __str__(self):
        return self.ten_danh_muc


class NhaCungCap(BangMySQL):
    ten_nha_cung_cap = models.CharField('Tên nhà cung cấp', max_length=150)
    so_dien_thoai = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(max_length=120, blank=True, null=True)
    dia_chi = models.CharField(max_length=255, blank=True, null=True)

    class Meta(BangMySQL.Meta):
        db_table = 'nha_cung_cap'
        ordering = ['ten_nha_cung_cap', 'pk']

    def __str__(self):
        return self.ten_nha_cung_cap


class KhachHang(BangMySQL):
    ho_ten = models.CharField(max_length=120)
    so_dien_thoai = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(max_length=120, unique=True, blank=True, null=True)
    dia_chi = models.CharField(max_length=255, blank=True, null=True)
    ngay_tao = models.DateTimeField(default=timezone.now, null=True)

    class Meta(BangMySQL.Meta):
        db_table = 'khach_hang'

    def __str__(self):
        return self.ho_ten


class TaiKhoan(BangMySQL):
    VAI_TRO_NOI_BO = ('admin', 'nhan_vien')
    VAI_TRO_KHACH_HANG = 'khach_hang'
    VAI_TRO_TAI_KHOAN_MAU = {
        'admin3t': 'admin',
        'nhanvien3t': 'nhan_vien',
        'an3t': VAI_TRO_KHACH_HANG,
        'binh3t': VAI_TRO_KHACH_HANG,
    }
    MAT_KHAU_MAU_CU = '12345'

    ten_dang_nhap = models.CharField(max_length=80, unique=True)
    mat_khau_hash = models.CharField(max_length=255)
    vai_tro = models.CharField(max_length=10, default=VAI_TRO_KHACH_HANG)
    khach_hang = models.OneToOneField(KhachHang, models.SET_NULL, blank=True, null=True)
    hoat_dong = models.BooleanField(default=True)

    @classmethod
    def duoc_dang_nhap(cls):
        return cls.objects.filter(hoat_dong=True).filter(
            models.Q(vai_tro__in=cls.VAI_TRO_NOI_BO)
            | models.Q(vai_tro=cls.VAI_TRO_KHACH_HANG, khach_hang_id__isnull=False),
        )

    @property
    def la_khach_hang(self):
        return self.vai_tro == self.VAI_TRO_KHACH_HANG

    @property
    def con_mat_khau_mau_cu(self):
        return (
            self.vai_tro == self.VAI_TRO_TAI_KHOAN_MAU.get(self.ten_dang_nhap)
            and self.mat_khau_hash == self.MAT_KHAU_MAU_CU
        )

    class Meta(BangMySQL.Meta):
        db_table = 'tai_khoan'


class SanPham(BangMySQL):
    class TrangThai(models.TextChoices):
        DANG_BAN = 'dang_ban', 'Được xuất'
        NGUNG_BAN = 'ngung_ban', 'Ngừng xuất'

    ma_san_pham = models.CharField('Mã thiết bị', max_length=30, unique=True)
    ten_san_pham = models.CharField('Tên thiết bị', max_length=180)
    danh_muc = models.ForeignKey(DanhMuc, models.PROTECT, verbose_name='Danh mục')
    nha_cung_cap = models.ForeignKey(
        NhaCungCap, models.PROTECT, verbose_name='Nhà cung cấp', blank=True, null=True,
    )
    thuong_hieu = models.CharField('Thương hiệu', max_length=100, blank=True, null=True)
    mo_ta = models.TextField('Mô tả', blank=True, null=True)
    thong_so_ky_thuat = models.TextField('Thông số kỹ thuật', blank=True, null=True)
    gia = models.DecimalField(
        'Đơn giá xuất (₫)', max_digits=15, decimal_places=2, validators=[MinValueValidator(0)],
    )
    so_luong = models.IntegerField(
        'Tồn đầu kỳ', default=0,
        validators=[MinValueValidator(0), MaxValueValidator(SO_LUONG_TOI_DA)],
    )
    anh_dai_dien = models.CharField('Đường dẫn ảnh', max_length=255, blank=True, default='')
    trang_thai = models.CharField(
        'Trạng thái', max_length=10, choices=TrangThai, default=TrangThai.DANG_BAN,
    )
    ngay_tao = models.DateTimeField(default=timezone.now, null=True)

    class Meta(BangMySQL.Meta):
        db_table = 'san_pham'
        ordering = ['ma_san_pham', 'pk']

    def __str__(self):
        return f'{self.ma_san_pham} · {self.ten_san_pham}'

    @property
    def trang_thai_ton_kho(self):
        if self.so_luong == 0:
            return 'Hết hàng'
        if self.so_luong < NGUONG_CANH_BAO_TON:
            return 'Sắp hết hàng'
        return 'Còn hàng'

    @property
    def lop_trang_thai_ton_kho(self):
        if self.so_luong == 0:
            return 'status-critical'
        if self.so_luong < NGUONG_CANH_BAO_TON:
            return 'status-warning'
        return 'status-green'

    @property
    def anh_url(self):
        return _anh_san_pham_url(self.anh_dai_dien)


class AnhSanPham(BangMySQL):
    san_pham = models.ForeignKey(SanPham, models.CASCADE)
    duong_dan = models.CharField(max_length=255)
    mo_ta = models.CharField(max_length=255, blank=True, null=True)

    class Meta(BangMySQL.Meta):
        db_table = 'anh_san_pham'

    @property
    def anh_url(self):
        return _anh_san_pham_url(self.duong_dan)


class DonHang(BangMySQL):
    class TrangThai(models.TextChoices):
        CHO_XAC_NHAN = 'cho_xac_nhan', 'Chờ xác nhận'
        HOAN_THANH = 'hoan_thanh', 'Hoàn thành'
        DA_HUY = 'da_huy', 'Đã hủy'

    NHAN_TRANG_THAI_XUAT = {
        TrangThai.CHO_XAC_NHAN: 'Chờ xuất',
        TrangThai.HOAN_THANH: 'Đã xuất',
        TrangThai.DA_HUY: TrangThai.DA_HUY.label,
    }

    khach_hang = models.ForeignKey(KhachHang, models.PROTECT)
    ngay_dat = models.DateTimeField(null=True)
    tong_tien = models.DecimalField(max_digits=15, decimal_places=2)
    trang_thai = models.CharField(max_length=30, choices=TrangThai)
    dia_chi_giao = models.CharField(max_length=255, blank=True, null=True)
    ghi_chu = models.CharField(max_length=255, blank=True, null=True)

    class Meta(BangMySQL.Meta):
        db_table = 'don_hang'
        ordering = ['-ngay_dat', '-pk']

    @property
    def trang_thai_phieu_xuat(self):
        return self.NHAN_TRANG_THAI_XUAT.get(self.trang_thai, self.get_trang_thai_display())


class ChiTietDonHang(BangMySQL):
    don_hang = models.ForeignKey(DonHang, models.CASCADE)
    san_pham = models.ForeignKey(SanPham, models.PROTECT)
    so_luong = models.IntegerField()
    don_gia = models.DecimalField(max_digits=15, decimal_places=2)

    class Meta(BangMySQL.Meta):
        db_table = 'chi_tiet_don_hang'

    @property
    def thanh_tien(self):
        return self.so_luong * self.don_gia


class PhieuNhap(BangMySQL):
    san_pham = models.ForeignKey(SanPham, models.PROTECT, verbose_name='Thiết bị')
    nha_cung_cap = models.ForeignKey(NhaCungCap, models.PROTECT, verbose_name='Nhà cung cấp')
    so_luong_nhap = models.IntegerField(
        'Số lượng nhập', validators=[MinValueValidator(1), MaxValueValidator(SO_LUONG_TOI_DA)],
    )
    gia_nhap = models.DecimalField(
        'Đơn giá nhập (₫)', max_digits=15, decimal_places=2, validators=[MinValueValidator(0)],
    )
    ngay_nhap = models.DateTimeField(default=timezone.now, null=True)
    ghi_chu = models.CharField('Ghi chú', max_length=255, blank=True, null=True)

    class Meta(BangMySQL.Meta):
        db_table = 'phieu_nhap'
        ordering = ['-ngay_nhap', '-pk']

    @property
    def thanh_tien(self):
        return self.so_luong_nhap * self.gia_nhap
