#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
from getpass import getpass
import os
import sys


def cau_hinh_mysql():
    if 'MYSQL_PASSWORD' in os.environ:
        return
    if not sys.stdin.isatty():
        raise SystemExit('Mở PowerShell để nhập mật khẩu MySQL, hoặc đặt biến MYSQL_PASSWORD.')
    try:
        os.environ['MYSQL_PASSWORD'] = getpass(
            f"Mật khẩu MySQL trong Workbench ({os.environ.get('MYSQL_USER') or 'root'}): ",
        )
    except (EOFError, KeyboardInterrupt):
        raise SystemExit('Đã hủy nhập mật khẩu MySQL.') from None


def kiem_tra_mat_khau_mysql():
    """Cho phép nhập lại mật khẩu khi MySQL từ chối đăng nhập trong terminal."""
    import django
    from django.db import DatabaseError, connection

    django.setup()
    for lan_thu in range(3):
        try:
            connection.ensure_connection()
            connection.close()
            return
        except DatabaseError as exc:
            nguyen_nhan = exc
            la_loi_dang_nhap = False
            while nguyen_nhan is not None:
                if getattr(nguyen_nhan, 'errno', None) == 1045 or (
                    nguyen_nhan.args and nguyen_nhan.args[0] == 1045
                ):
                    la_loi_dang_nhap = True
                    break
                nguyen_nhan = nguyen_nhan.__cause__
            connection.close()
            if not la_loi_dang_nhap or not sys.stdin.isatty():
                raise
            if lan_thu == 2:
                raise SystemExit(
                    'MySQL từ chối đăng nhập sau 3 lần. Kiểm tra tài khoản và mật khẩu trong Workbench.',
                ) from None
            print(
                'MySQL từ chối đăng nhập (1045). Hãy nhập lại mật khẩu kết nối Workbench.',
                file=sys.stderr,
            )
            try:
                mat_khau = getpass(
                    f"Mật khẩu MySQL ({connection.settings_dict['USER']}): ",
                )
            except (EOFError, KeyboardInterrupt):
                raise SystemExit('Đã hủy nhập mật khẩu MySQL.') from None
            os.environ['MYSQL_PASSWORD'] = mat_khau
            connection.settings_dict['PASSWORD'] = mat_khau


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc

    lenh = sys.argv[1] if len(sys.argv) > 1 else ''
    tham_so = sys.argv[2:]
    dung_mysql = lenh in {'runserver', 'kiem_tra_mysql', 'tao_tai_khoan', 'chuyen_mat_khau_mau'}
    if lenh == 'check':
        dung_mysql = any(
            gia_tri == '--database' or gia_tri.startswith('--database=')
            for gia_tri in tham_so
        )

    if dung_mysql and not {'-h', '--help', '--version'}.intersection(tham_so):
        from django.db import DatabaseError, InterfaceError

        cau_hinh_mysql()
        if os.environ.get('RUN_MAIN') != 'true':
            try:
                kiem_tra_mat_khau_mysql()
            except (DatabaseError, InterfaceError) as exc:
                raise SystemExit(f'Không kết nối được MySQL: {exc}') from None
        if lenh == 'runserver' and os.environ.get('RUN_MAIN') != 'true':
            execute_from_command_line([sys.argv[0], 'kiem_tra_mysql'])

    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
