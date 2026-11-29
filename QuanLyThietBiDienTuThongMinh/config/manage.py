#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
from getpass import getpass
import os
import sys


def cau_hinh_mysql():
    os.environ.setdefault('MYSQL_USER', 'root')
    if 'MYSQL_PASSWORD' in os.environ:
        return
    if not sys.stdin.isatty():
        raise SystemExit('Mở PowerShell để nhập mật khẩu MySQL, hoặc đặt biến MYSQL_PASSWORD.')
    try:
        os.environ['MYSQL_PASSWORD'] = getpass(
            f"Mật khẩu MySQL trong Workbench ({os.environ['MYSQL_USER']}): ",
        )
    except (EOFError, KeyboardInterrupt):
        raise SystemExit('Đã hủy nhập mật khẩu MySQL.') from None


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

    if (
        sys.argv[1:2] and sys.argv[1] in {
            'runserver', 'kiem_tra_mysql', 'tao_tai_khoan', 'chuyen_mat_khau_mau',
        }
        and not {'-h', '--help', '--version'}.intersection(sys.argv[2:])
    ):
        cau_hinh_mysql()
        if sys.argv[1] == 'runserver' and os.environ.get('RUN_MAIN') != 'true':
            execute_from_command_line([sys.argv[0], 'kiem_tra_mysql'])

    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
