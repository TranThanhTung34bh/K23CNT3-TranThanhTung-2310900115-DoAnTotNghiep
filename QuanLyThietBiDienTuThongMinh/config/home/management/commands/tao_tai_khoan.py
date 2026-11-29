from getpass import getpass

from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand, CommandError
from django.db import DatabaseError, IntegrityError

from home.models import TaiKhoan


class Command(BaseCommand):
    help = 'Tạo tài khoản quản trị hoặc nhân viên trong bảng tai_khoan.'

    def add_arguments(self, parser):
        parser.add_argument('ten_dang_nhap')
        parser.add_argument('--vai-tro', choices=TaiKhoan.VAI_TRO_NOI_BO, default='admin')

    def handle(self, *args, **options):
        ten = options['ten_dang_nhap'].strip()
        if not ten or len(ten) > 80:
            raise CommandError('Tên đăng nhập phải dài từ 1 đến 80 ký tự.')

        try:
            if TaiKhoan.objects.filter(ten_dang_nhap=ten).exists():
                raise CommandError('Tên đăng nhập này đã tồn tại.')

            mat_khau = getpass('Mật khẩu mới: ')
            if not 8 <= len(mat_khau) <= 256 or not mat_khau.strip():
                raise CommandError('Mật khẩu phải dài từ 8 đến 256 ký tự.')
            if getpass('Nhập lại mật khẩu: ') != mat_khau:
                raise CommandError('Hai mật khẩu không khớp.')

            TaiKhoan.objects.create(
                ten_dang_nhap=ten,
                mat_khau_hash=make_password(mat_khau),
                vai_tro=options['vai_tro'],
            )
        except IntegrityError as exc:
            raise CommandError('Tên đăng nhập đã được sử dụng.') from exc
        except DatabaseError as exc:
            raise CommandError(f'Không thể ghi tài khoản vào MySQL. {exc}') from exc

        self.stdout.write(self.style.SUCCESS(f'Đã tạo tài khoản {ten}.'))
