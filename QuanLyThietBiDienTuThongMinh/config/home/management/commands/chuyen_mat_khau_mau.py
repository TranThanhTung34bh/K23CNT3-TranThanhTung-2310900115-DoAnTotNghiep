from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand, CommandError
from django.db import DatabaseError, connection, transaction

from home.models import TaiKhoan


class Command(BaseCommand):
    help = 'Chuyển mật khẩu văn bản của bốn tài khoản mẫu thành mã băm Django.'

    def handle(self, *args, **options):
        so_tai_khoan = 0

        try:
            with transaction.atomic():
                tai_khoan_mau = TaiKhoan.objects.select_for_update().filter(
                    ten_dang_nhap__in=TaiKhoan.VAI_TRO_TAI_KHOAN_MAU,
                    mat_khau_hash=TaiKhoan.MAT_KHAU_MAU_CU,
                ).order_by('pk')
                for tai_khoan in tai_khoan_mau:
                    if tai_khoan.con_mat_khau_mau_cu:
                        tai_khoan.mat_khau_hash = make_password(tai_khoan.mat_khau_hash)
                        tai_khoan.save(update_fields=['mat_khau_hash'])
                        so_tai_khoan += 1
        except DatabaseError as exc:
            raise CommandError(f'Không thể chuyển mật khẩu mẫu. {exc}') from exc

        ten_database = connection.settings_dict['NAME']
        self.stdout.write(self.style.SUCCESS(
            f'Đã chuyển mật khẩu cho {so_tai_khoan} tài khoản mẫu trong {ten_database}.',
        ))
