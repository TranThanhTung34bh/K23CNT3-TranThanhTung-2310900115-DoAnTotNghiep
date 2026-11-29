from django.urls import path

from . import views

app_name = 'home'

urlpatterns = [
    path('', views.trang_chu, name='trang_chu'),
    path('bao-cao/', views.bao_cao, name='bao_cao'),
    path('dang-nhap/', views.dang_nhap, name='dang_nhap'),
    path('dang-xuat/', views.dang_xuat, name='dang_xuat'),
    path('thiet-bi/', views.danh_sach_thiet_bi, name='thiet_bi'),
    path('thiet-bi/them/', views.them_thiet_bi, name='them_thiet_bi'),
    path('thiet-bi/<int:pk>/', views.chi_tiet_thiet_bi, name='chi_tiet_thiet_bi'),
    path('thiet-bi/<int:pk>/sua/', views.sua_thiet_bi, name='sua_thiet_bi'),
    path('thiet-bi/<int:pk>/xoa/', views.xoa_thiet_bi, name='xoa_thiet_bi'),
    path('danh-muc/', views.danh_sach_danh_muc, name='danh_muc'),
    path('nha-cung-cap/', views.danh_sach_nha_cung_cap, name='nha_cung_cap'),
    path('nhap-kho/', views.danh_sach_phieu_nhap, name='nhap_kho'),
    path('nhap-kho/them/', views.them_phieu_nhap, name='them_phieu_nhap'),
    path('khach-hang/', views.danh_sach_khach_hang, name='khach_hang'),
    path('don-hang/', views.danh_sach_don_hang, name='don_hang'),
    path('don-hang/<int:pk>/', views.chi_tiet_don_hang, name='chi_tiet_don_hang'),
    path('ho-so-cua-toi/', views.ho_so_khach_hang, name='ho_so_khach_hang'),
]
