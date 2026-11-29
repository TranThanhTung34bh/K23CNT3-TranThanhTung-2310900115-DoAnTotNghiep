"""Khởi động website 3T từ PowerShell trên Windows."""

import argparse
from getpass import getpass
import os
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description='Kiểm tra MySQL và chạy website 3T.')
    parser.add_argument('--tao-tai-khoan', metavar='TEN', help='Tạo tài khoản quản trị rồi chạy web.')
    args = parser.parse_args()

    root = Path(__file__).resolve().parent
    env = os.environ.copy()
    env['MYSQL_USER'] = env.get('MYSQL_USER') or 'root'
    if 'MYSQL_PASSWORD' not in env:
        if not sys.stdin.isatty():
            print('Hãy mở PowerShell để nhập mật khẩu MySQL.', file=sys.stderr)
            return 1
        env['MYSQL_PASSWORD'] = getpass(f"Mật khẩu MySQL trong Workbench ({env['MYSQL_USER']}): ")

    manage = [sys.executable, str(root / 'config' / 'manage.py')]
    if args.tao_tai_khoan:
        check = subprocess.run([*manage, 'kiem_tra_mysql'], cwd=root, env=env)
        if check.returncode:
            return check.returncode
        account = subprocess.run(
            [*manage, 'tao_tai_khoan', args.tao_tai_khoan], cwd=root, env=env,
        )
        if account.returncode:
            return account.returncode

    return subprocess.run([*manage, 'runserver'], cwd=root, env=env).returncode


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
