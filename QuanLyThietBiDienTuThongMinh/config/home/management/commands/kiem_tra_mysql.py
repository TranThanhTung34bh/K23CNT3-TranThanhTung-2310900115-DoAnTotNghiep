from django.apps import apps
from django.core.exceptions import ImproperlyConfigured
from django.core.management.base import BaseCommand, CommandError
from django.db import DatabaseError, connection


class Command(BaseCommand):
    help = 'Kiểm tra kết nối và các bảng nghiệp vụ trong schema MySQL của website.'

    def handle(self, *args, **options):
        try:
            connection.ensure_connection()
            so_ban_ghi = {}
            for model in apps.get_app_config('home').get_models():
                bang = model._meta.db_table
                model.objects.order_by('pk').first()
                if bang not in so_ban_ghi:
                    so_ban_ghi[bang] = model._base_manager.count()
        except (DatabaseError, ImproperlyConfigured) as exc:
            raise CommandError(f'Kiểm tra MySQL thất bại. {exc}') from exc

        self.stdout.write(self.style.SUCCESS(
            f"MySQL đã kết nối với {connection.settings_dict['NAME']}. "
            f'Đọc được {len(so_ban_ghi)} bảng.',
        ))
        for bang, so_luong in so_ban_ghi.items():
            self.stdout.write(f'  {bang}: {so_luong} bản ghi')
