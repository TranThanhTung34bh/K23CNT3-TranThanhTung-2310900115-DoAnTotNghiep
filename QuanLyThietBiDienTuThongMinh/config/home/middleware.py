import logging

from django.core.exceptions import PermissionDenied
from django.db import InterfaceError, OperationalError, ProgrammingError
from django.shortcuts import redirect, render
from django.utils.crypto import constant_time_compare, salted_hmac

from .models import TaiKhoan

logger = logging.getLogger(__name__)
LOI_MYSQL = (InterfaceError, OperationalError, ProgrammingError)


def dau_phien(tai_khoan):
    return salted_hmac('home.tai_khoan', tai_khoan.mat_khau_hash, algorithm='sha256').hexdigest()


class TaiKhoanMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_view(self, request, view, args, kwargs):
        request.tai_khoan = None
        if request.resolver_match.url_name in {'dang_nhap', 'dang_xuat'}:
            return None
        if request.resolver_match.namespace != 'home':
            return None

        ma_tai_khoan = request.session.get('tai_khoan_id')
        if ma_tai_khoan is None:
            return redirect('home:dang_nhap')

        try:
            tai_khoan = TaiKhoan.duoc_dang_nhap().filter(pk=ma_tai_khoan).first()
        except LOI_MYSQL:
            logger.exception('Lỗi MySQL khi kiểm tra phiên đăng nhập.')
            return render(request, 'loi_co_so_du_lieu.html', status=503)

        if tai_khoan is None or not constant_time_compare(
            request.session.get('dau_phien', ''), dau_phien(tai_khoan),
        ):
            request.session.flush()
            return redirect('home:dang_nhap')

        request.tai_khoan = tai_khoan
        if tai_khoan.la_khach_hang:
            trang = request.resolver_match.url_name
            if trang == 'trang_chu':
                return redirect('home:don_hang')
            if trang not in {'don_hang', 'chi_tiet_don_hang', 'ho_so_khach_hang'}:
                raise PermissionDenied
        return None

    def process_exception(self, request, exception):
        if isinstance(exception, LOI_MYSQL):
            if request.resolver_match.namespace == 'home':
                logger.error('Lỗi MySQL khi xử lý trang.', exc_info=exception)
                return render(request, 'loi_co_so_du_lieu.html', status=503)
        return None
