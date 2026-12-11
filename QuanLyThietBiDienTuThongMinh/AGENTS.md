# Ghi chú dự án Quản lý thiết bị điện tử thông minh 3T

## Cách tiếp tục dự án

- Đọc tệp này trước khi sửa. Giữ lịch sử cũ và thêm một mục có ngày, yêu cầu, tệp đã sửa, cách kiểm thử, kết quả và phần còn chờ sau mỗi lượt thay đổi.
- Giữ HTML theo cách xuống dòng và thụt lề bốn dấu cách của `config/home/template/home.html`. Dùng lại `base.html`, các đoạn HTML dùng chung và `site.css` khi sửa giao diện.
- `QuanLyThietBiDienTuThongMinh.sql` là tệp nguồn duy nhất cho cấu trúc và dữ liệu mẫu. Nếu cần đổi bảng, kiểm tra lệnh thay đổi áp dụng cho cả database mới lẫn database đã có dữ liệu. Rà lại model, form, trang hiển thị và khóa ngoại liên quan. `CREATE TABLE IF NOT EXISTS` chỉ tạo bảng còn thiếu.
- Chạy `manage.py check` và `manage.py kiem_tra_mysql` sau khi sửa cấu hình hoặc model. Với thay đổi ghi dữ liệu, kiểm thử trên MySQL tách biệt và đối chiếu các bản ghi liên quan trước và sau thao tác. Dùng tài khoản và dữ liệu thử nghiệm trên môi trường đó.

## Chạy trên máy Windows

Kết nối Workbench của dự án dùng MySQL 8.4.13 trên máy `tung34bh`, địa chỉ kết nối `127.0.0.1`, cổng `3306` và tài khoản MySQL `root`. Database là `quanly_thietbi_3t`. Mật khẩu MySQL và mật khẩu đăng nhập website là hai thông tin riêng.

### Lệnh chạy nhanh

Từ thư mục `config` chứa `manage.py`, chạy `py manage.py runserver`. Từ thư mục gốc, chạy `py .\config\manage.py runserver`. Lệnh tự hỏi mật khẩu MySQL nếu terminal chưa có biến `MYSQL_PASSWORD`, rồi kiểm tra 9 bảng và in số bản ghi mỗi bảng trước khi mở web. Mở [127.0.0.1:8000](http://127.0.0.1:8000/) sau khi Django báo đã chạy.

Nếu dùng `chay_web.py`, chương trình dùng cùng Python mà `py` đã chọn và kiểm tra 9 bảng trước khi khởi động.

### Thiết lập và chạy từng bước

1. Trong Workbench, mở và chạy toàn bộ `QuanLyThietBiDienTuThongMinh.sql` nếu database chưa được khởi tạo. Dùng kết nối của dự án. Dữ liệu mẫu gồm 17 danh mục, 36 mã thiết bị, 8 phiếu xuất và 10 phiếu nhập.
2. Mở PowerShell tại thư mục gốc, cùng cấp với tệp SQL. Cài thư viện vào Python đang dùng nếu cần.

   ```powershell
   py -m pip install -r requirements.txt
   ```

3. Kiểm tra kết nối và nhập mật khẩu MySQL khi terminal hỏi.

   ```powershell
   py .\config\manage.py check
   py .\config\manage.py kiem_tra_mysql
   ```

   Có thể đặt `MYSQL_HOST`, `MYSQL_PORT` và `MYSQL_USER` nếu dùng thông tin kết nối khác. Mật khẩu gõ trong terminal được ẩn và chỉ truyền cho lần chạy hiện tại. Nếu đã đặt `MYSQL_PASSWORD` trong môi trường, Django dùng giá trị đó.
4. Tạo tài khoản quản trị website một lần. Lệnh hỏi mật khẩu mới của website và ghi mật khẩu đã băm vào `tai_khoan`. Có thể dùng `--vai-tro nhan_vien` để tạo tài khoản nhân viên.

   ```powershell
   py .\config\manage.py tao_tai_khoan quantri3t
   ```

   Nếu schema của website đã có `admin3t`, `nhanvien3t`, `an3t` và `binh3t` từ SQL với mật khẩu `12345`, có thể đăng nhập trực tiếp bằng mật khẩu đó. Website chuyển mật khẩu còn lưu dạng văn bản sang mã băm ở lần đăng nhập thành công đầu tiên. Có thể chạy lệnh sau để chuyển trước khi đăng nhập.

   ```powershell
   py .\config\manage.py chuyen_mat_khau_mau
   ```

   Dữ liệu mẫu mới có thêm nhân viên `thukho_mau3t` và hai khách hàng `bacson_mau3t`, `minhphat_mau3t`. Mật khẩu demo của ba tài khoản được ghi ở chú thích cạnh lệnh `INSERT INTO tai_khoan`.

5. Khởi động website và mở [127.0.0.1:8000](http://127.0.0.1:8000/).

   ```powershell
   py .\config\manage.py runserver
   ```

Các lệnh trên chạy từ thư mục gốc. Khi terminal ở thư mục `config\config`, gõ `cd ..\..` để về gốc. `py` là launcher đã chạy được trên máy. `startapp` chỉ dùng khi cần tạo app Django mới và app `home` đã có sẵn.

### Xử lý lỗi kết nối

| Dấu hiệu | Kiểm tra |
| --- | --- |
| Thiếu `mysql.connector` | Từ thư mục gốc chạy `py -m pip install -r requirements.txt` bằng cùng lệnh `py` dùng khi khởi động. |
| MySQL 1045 | Kiểm tra username, mật khẩu Workbench và quyền của tài khoản trên database. |
| MySQL 1049 | Kiểm tra tên schema và chạy tệp SQL trong Workbench. |
| MySQL 2002/2003 | Kiểm tra MySQL đang chạy, host và cổng. |
| MySQL 1054/1146 | Đối chiếu các cột và bảng thực tế trong Workbench với tệp SQL. |
| Phiên đăng nhập hết sau khi chạy lại server | Khi chưa có `DJANGO_SECRET_KEY`, mỗi tiến trình Django dùng khóa phát sinh lúc khởi động. Có thể đặt một khóa riêng qua biến môi trường để giữ phiên qua lần chạy lại. |

## Cấu trúc và quy tắc dữ liệu

| Vị trí | Nội dung |
| --- | --- |
| `config/config/settings.py` | MySQL, thư mục template, static và media, cấu hình phiên cookie có chữ ký. |
| `config/home/models.py` | Ánh xạ 9 bảng bằng `managed = False`. |
| `config/home/urls.py`, `views.py`, `forms.py`, `ban_hang.py` | Đường dẫn, biểu mẫu, nghiệp vụ nhập và xuất kho. |
| `config/home/middleware.py` | Kiểm tra tài khoản, phiên đăng nhập và quyền vào các trang nội bộ hoặc trang đơn hàng. |
| `config/home/template/`, `config/home/static/home/site.css` | Giao diện tiếng Việt, HTML5, Bootstrap 5.3 và CSS riêng. |
| `config/home/management/commands/` | Kiểm tra MySQL và quản lý tài khoản nội bộ. |

- Website đọc và ghi trên schema MySQL duy nhất. Các model nghiệp vụ dùng bảng của SQL trực tiếp. Luồng cài đặt dùng tệp SQL và các lệnh ở trên. Vai trò `admin` và `nhan_vien` dùng trang nội bộ. Vai trò `khach_hang` có giao diện riêng để tra cứu đơn của mình và cập nhật hồ sơ liên hệ.
- Tồn kho được đặt lúc thêm thiết bị, tăng khi lưu phiếu nhập và giảm khi xác nhận xuất kho. Mỗi thao tác ghi chứng từ hoặc đổi trạng thái phiếu và cập nhật tồn trong cùng giao dịch có khóa dòng thiết bị. Biểu mẫu sửa thông tin thiết bị giữ nguyên tồn kho. Ngưỡng cảnh báo tồn hiện là 5 trong `models.py`.
- Thiết bị đã có phiếu nhập hoặc xuất được bảo vệ bởi khóa ngoại. Dùng trạng thái Ngừng xuất để giữ lịch sử. Xóa thiết bị chưa có lịch sử cũng xóa các dòng ảnh thuộc thiết bị đó.
- Ảnh đại diện lấy từ `san_pham.anh_dai_dien`. Trang chi tiết thiết bị đọc ảnh và mô tả từ `anh_san_pham`. Đặt ảnh thật vào `config/media/images/products/` theo đường dẫn trong SQL. Nếu thiếu tệp, trang hiển thị thông báo ở vị trí ảnh.
- Admin và nhân viên quản lý tồn kho, danh mục, nhà cung cấp, khách hàng, phiếu nhập và phiếu xuất. Admin quản lý tài khoản nhân viên. Phiếu xuất theo khách hàng dùng các bảng `don_hang` và `chi_tiet_don_hang` hiện có. Phiếu lưu đơn giá lúc lập và dùng địa chỉ hồ sơ nếu ô địa chỉ giao để trống. Phiếu chờ xuất chưa giữ thiết bị và có thể xác nhận hoặc hủy. Khách hàng tra cứu phiếu của mình dưới tên Đơn hàng và có thể cập nhật hồ sơ. Báo cáo xuất lọc theo ngày lập phiếu vì lược đồ hiện có chỉ lưu ngày lập.
- Trang nhập kho và báo cáo nhập đọc các dòng có số lượng nhập. Lệnh kiểm tra MySQL đếm tổng số dòng theo bảng vật lý.
- Bản này chạy nội bộ trên localhost. Bootstrap được tải qua CDN trong trình duyệt.

## Nhật ký thay đổi

### 2026-11-19 · Khởi tạo và phát triển bản đầu

- Kiểm tra lỗi terminal ban đầu. File `manage.py` ở `config/manage.py`. Launcher `py` chạy được và lệnh tạo app Django là `startapp`. Đã tạo app `home`. Phiên hiện tại tìm thấy app tại `config/home`.
- Giữ vị trí và cách trình bày mã của `home.html`. Phát triển trang tổng quan, đăng nhập/đăng xuất, tìm và lọc thiết bị, phân trang, thêm/sửa/xóa thiết bị, nhập kho, danh mục, nhà cung cấp và tra cứu đơn hàng.
- Chuyển cấu hình Django sang MySQL theo kết nối Workbench. Thêm lệnh `kiem_tra_mysql` và `tao_tai_khoan`. Trong SQL chỉ cập nhật dòng chú thích hướng dẫn tạo tài khoản.
- Đã chạy thử với MySQL 8.4.13 tách biệt. Nạp cùng tệp SQL hai lần, đọc đủ 9 bảng và giữ đúng 14 danh mục, 30 thiết bị, 2 đơn hàng, 3 phiếu nhập mẫu. `manage.py check` thành công.
- Đã kiểm thử đăng nhập đúng/sai, CSRF, đăng xuất, tất cả các màn hình, tìm lọc, phân trang, mã thiết bị trùng, đường dẫn ảnh không hợp lệ, thêm/sửa/xóa thiết bị, bảo vệ lịch sử và hai phiếu nhập đồng thời.
- Cổng MySQL của Workbench đã phản hồi tại `127.0.0.1:3306` và cấu hình địa chỉ/cổng/username đã được đối chiếu. Xác thực với schema đang dùng trong Workbench cần mật khẩu do người dùng nhập tại máy. Các thao tác kiểm thử ghi dữ liệu chạy trên MySQL tách biệt.

### 2026-11-20 · Hoàn tất kiểm tra bản đầu

- `manage.py check --database default` và `manage.py kiem_tra_mysql` đều thành công trên MySQL tách biệt. Trang đăng nhập và tệp CSS trả HTTP 200. Cửa sổ xem trước hết thời gian chờ cấp quyền, nên phần bố cục chưa được kiểm tra trực quan.

### 2026-11-20 · Sửa cách khởi động từ terminal

- Tái hiện lỗi `Error loading MySQLdb module` khi dùng `py manage.py runserver` với Python hệ thống. Môi trường `.venv` có mysqlclient 2.3.2 và chạy `manage.py check` thành công.
- Thêm `chay_web.py` để chọn Python trong `.venv`, hỏi mật khẩu Workbench trong terminal và kiểm tra MySQL trước khi chạy. Có tùy chọn tạo tài khoản website lần đầu. Mật khẩu MySQL được truyền cho tiến trình con theo biến môi trường trong lần chạy đó.
- Đã chạy thử từ thư mục `config` với MySQL tách biệt và tệp SQL của dự án. Lệnh kiểm tra đọc đủ 9 bảng, Django khởi động và trang đăng nhập trả HTTP 200. Kết nối Workbench thực tế cần nhập mật khẩu tại máy.

### 2026-11-20 · Chạy trực tiếp bằng Python hệ thống

- Xác nhận Python mà `py` gọi đã có mysqlclient 2.3.2. Cập nhật `config/manage.py` để các lệnh chạy server, kiểm tra MySQL và tạo tài khoản hỏi mật khẩu Workbench nếu cần. `chay_web.py` cũng dùng Python đã gọi nó.
- `py manage.py check` thành công. Đã kiểm tra nhánh hỏi mật khẩu, đọc chín bảng trên MySQL tách biệt và mở trang đăng nhập bằng `py manage.py runserver` với HTTP 200. Xác thực với MySQL của Workbench cần nhập mật khẩu thật trong terminal.

### 2026-11-20 · Tắt tự kích hoạt `.venv` trong terminal VS Code

- Thêm `.vscode/settings.json` để tắt tự kích hoạt môi trường Python khi mở terminal mới của dự án. Ghi lại thay đổi trong `AGENTS.md`.
- Đã xác nhận tệp JSON hợp lệ, tiện ích Python Environments đang cài hỗ trợ thiết lập này và `py` gọi Python hệ thống trong PowerShell. `py .\config\manage.py check` thành công.
- Chưa thử trực tiếp trong cửa sổ VS Code. `py .\config\manage.py kiem_tra_mysql` còn chờ mật khẩu MySQL.

### 2026-11-20 · Dùng mật khẩu của tài khoản nội bộ có sẵn trong SQL

- Thêm `config/home/management/commands/chuyen_mat_khau_mau.py` và cập nhật `config/manage.py` để hỏi mật khẩu MySQL khi chạy lệnh. Lệnh chỉ chuyển giá trị `12345` còn lưu dạng văn bản của `admin3t` và `nhanvien3t` đúng vai trò. Giữ nguyên tệp SQL.
- Nạp SQL vào MySQL 8.4.13 tách biệt. `manage.py check` và `manage.py kiem_tra_mysql` thành công. Đã đối chiếu bản ghi trước và sau, kiểm thử đăng nhập bằng cả hai tài khoản, kiểm thử mật khẩu sai và chạy lại lệnh với kết quả 0 bản ghi thay đổi.
- Chưa áp dụng lên database đang dùng vì cần mật khẩu MySQL của người dùng.

### 2026-11-20 · Chọn đúng schema khi đăng nhập bằng tài khoản SQL

- Tệp SQL tạo `quanly_thietbi_3t_mau`, còn Django mặc định dùng `quanly_thietbi_3t`. Thêm `MYSQL_DATABASE` trong `config/config/settings.py` và in tên schema khi chạy `chuyen_mat_khau_mau`. Giữ schema mặc định và tệp SQL hiện có.
- `manage.py check` thành công với cấu hình mặc định. Trên MySQL tách biệt, đặt `MYSQL_DATABASE=quanly_thietbi_3t_mau` rồi chạy `check --database default` và `kiem_tra_mysql`. Đã đối chiếu bản ghi, kiểm thử đăng nhập với hai tài khoản nội bộ và xác nhận chạy lại lệnh không ghi thêm bản ghi.
- Chưa xác nhận tài khoản trong MySQL đang dùng vì cần mật khẩu MySQL.

### 2026-11-20 · Dùng schema MySQL `quanly_thietbi_3t` và đăng nhập trực tiếp

- Đặt cố định `quanly_thietbi_3t` trong `config/config/settings.py` theo tên database người dùng xác nhận. Cập nhật `kiem_tra_mysql.py` để in tên schema đã kết nối. Giữ nguyên tệp SQL.
- Cập nhật `models.py`, `views.py` và `chuyen_mat_khau_mau.py` để dùng chung quy tắc nhận diện mật khẩu cũ của `admin3t` và `nhanvien3t`. Khi đăng nhập đúng mật khẩu còn lưu dạng văn bản, website khóa bản ghi và chuyển sang mã băm trong cùng giao dịch.
- `manage.py check` và `manage.py kiem_tra_mysql` thành công trên MySQL tách biệt. Đã đối chiếu dữ liệu trước và sau, kiểm thử phiên đăng nhập, mật khẩu sai, tài khoản bị vô hiệu hóa và lệnh chuyển thủ công.
- Đã đăng nhập bằng `admin3t` trên web đang chạy ở `127.0.0.1:8000` và mở được trang tổng quan. Kiểm tra MySQL trực tiếp trên phiên làm việc vẫn cần mật khẩu Workbench.

### 2026-11-20 · Dùng đủ các bảng trong `quanly_thietbi_3t`

- Cập nhật `config/manage.py`, `chay_web.py` và `kiem_tra_mysql.py` để kiểm tra cả chín bảng khi chạy web và đếm bản ghi từng bảng từ schema đang kết nối.
- Cập nhật `models.py`, `views.py`, `urls.py`, `dieu_huong.html`, `chi_tiet_thiet_bi.html` và thêm `khach_hang.html` để đọc danh sách khách hàng và ảnh sản phẩm từ các bảng tương ứng. Giữ nguyên tệp SQL.
- `manage.py check` và `manage.py kiem_tra_mysql` thành công trên MySQL tách biệt và MySQL đang dùng. Đã thử các trang nghiệp vụ trên MySQL tách biệt, xác nhận `runserver` khởi động với đủ bảng và báo lỗi khi thiếu bảng. Trang khách hàng và ảnh sản phẩm đã được kiểm tra qua HTTP trên web đang chạy. Không còn bước kiểm thử bắt buộc đang chờ.

### 2026-11-20 · Cho cả bốn tài khoản SQL đăng nhập

- Cập nhật `models.py`, `views.py`, `middleware.py`, `settings.py` và `chuyen_mat_khau_mau.py` để nhận tài khoản khách hàng có hồ sơ liên kết và chuyển mật khẩu mẫu sang mã băm. Cập nhật `base.html`, `dieu_huong.html` và `chi_tiet_don_hang.html` cho trang đơn hàng khách hàng. Giữ nguyên tệp SQL.
- `manage.py check` và `manage.py kiem_tra_mysql` thành công trên MySQL tách biệt. Đã thử cả bốn tài khoản, mật khẩu sai, đăng xuất, tài khoản không hoạt động hoặc thiếu hồ sơ, và đối chiếu mật khẩu trước và sau đăng nhập. Đã kiểm tra khách chỉ xem được đơn của mình và không có quyền vào các trang nội bộ.
- Đã đăng nhập thành công bằng cả bốn tài khoản trên web đang chạy và kiểm tra quyền xem đơn của hai tài khoản khách hàng. Không còn bước kiểm thử bắt buộc đang chờ.

### 2026-11-20 · Bổ sung ảnh cho dữ liệu sản phẩm mẫu

- Thêm 30 tệp JPEG minh họa 500 × 500 vào `config/media/images/products/`, đặt tên theo đường dẫn trong `QuanLyThietBiDienTuThongMinh.sql`. Dùng ImageGen tạo ảnh theo từng loại thiết bị, chụp góc ba phần tư trên nền xám nhạt với ánh sáng studio dịu.
- `py .\config\manage.py check` thành công. Đã đối chiếu 30 đường dẫn trong SQL với cả ảnh đại diện và ảnh chi tiết. Django test client nhận HTTP 200 và `image/jpeg` cho cả 30 URL.
- Chưa đối chiếu dữ liệu của schema Workbench đang dùng. Không cần chạy lại SQL nếu dữ liệu hiện tại đã chứa các đường dẫn mẫu.

### 2026-11-20 · Làm mới giao diện quản lý thiết bị

- Cập nhật `config/home/static/home/site.css` với tông xanh đậm và xanh ngọc, làm nổi mục điều hướng đang mở, số liệu tồn kho, nút và ô nhập liệu. Điều chỉnh `home.html`, `thiet_bi.html` và `chi_tiet_thiet_bi.html` để trình bày phần tổng quan, ảnh thu nhỏ và thư viện ảnh.
- `py .\config\manage.py check` thành công. Đã dựng trang tổng quan, danh sách thiết bị, chi tiết thiết bị và đăng nhập bằng dữ liệu mẫu, kiểm tra trong Edge ở chiều rộng 1440 px và 390 px. Cả bốn trang vừa khung 390 px, bảng rộng cuộn ngang trong khung riêng, ảnh thu nhỏ tải được và hàng thiếu ảnh có ô giữ chỗ.
- Chưa chạy lại các trang đã đăng nhập với MySQL Workbench đang dùng. Bản xem trước dùng dữ liệu mẫu và các tệp ảnh trong dự án.

### 2026-11-20 · Thêm tóm tắt đơn hàng cho khách hàng

- Cập nhật `config/home/views.py`, `config/home/template/don_hang.html` và `config/home/template/bang_don_hang.html`. Trang khách hàng chào theo họ tên, hiển thị tổng số đơn và số đơn theo từng trạng thái, đồng thời bỏ cột tên khách hàng khỏi bảng cá nhân. Dùng lại giao diện tổng quan hiện có.
- `py .\config\manage.py check` thành công. Đã dùng Django test client với dữ liệu tạm trong SQLite để thử đăng nhập, phân trang, tài khoản chưa có đơn, giao diện nhân viên, khách chưa đăng nhập và quyền xem chi tiết. Số liệu tính trên toàn bộ đơn của đúng khách hàng. Truy cập chi tiết của khách khác trả HTTP 404.
- Chưa đối chiếu số liệu với MySQL Workbench đang dùng. Thay đổi chỉ đọc dữ liệu đơn hàng.

### 2026-11-20 · Tách giao diện khách hàng và bổ sung chức năng

- Chỉnh `config/home/static/home/site.css`, `base.html`, `don_hang.html`, `bang_don_hang.html` và `chi_tiet_don_hang.html`. Thêm `dieu_huong_khach_hang.html`, `don_hang_cua_toi.html`, `ho_so_khach_hang.html` và `trang_thai_don_hang.html`. Khách hàng có thanh điều hướng ngang, lịch sử đơn dạng thẻ và trang hồ sơ.
- Cập nhật `forms.py`, `views.py`, `urls.py` và `middleware.py` trong `config/home/`. Khách có thể tìm theo mã đơn, lọc trạng thái và sửa họ tên, điện thoại, email, địa chỉ liên hệ của chính mình.
- `manage.py check --database default` và `manage.py kiem_tra_mysql` thành công trên MySQL 8.4.13 tách biệt nạp từ SQL của dự án. Kiểm thử bốn tài khoản, tìm kiếm, lọc, phân trang, quyền xem chi tiết, CSRF và email trùng. Đối chiếu trước và sau thao tác lưu cho thấy chỉ hồ sơ của khách đang đăng nhập thay đổi. Kiểm tra ba trang khách hàng trong Edge ở chiều rộng 320, 390 và 1440 px.
- Chưa chạy thao tác lưu hồ sơ trên MySQL Workbench đang dùng. Có thể dùng cấu trúc và dữ liệu hiện tại.

### 2026-11-20 · Sửa bố cục khách hàng và làm mới CSS

- Cập nhật `base.html` để khu vực khách hàng dùng khung riêng và HTML trỏ tới URL CSS có phiên bản mới. Ảnh báo lỗi có dấu hiệu dùng CSS cũ, khiến khung khách hàng bị áp lưới của trang nội bộ.
- Chỉnh `site.css` và `ho_so_khach_hang.html` với tông kem và nâu, căn lại thanh điều hướng, thẻ thống kê, bộ lọc, thẻ đơn và biểu mẫu hồ sơ.
- `py .\config\manage.py check` thành công. Django đang chạy trả HTTP 200 cho URL CSS mới và nội dung khớp tệp trong dự án. Kiểm tra trang đơn hàng, chi tiết và hồ sơ bằng dữ liệu mẫu trong Edge ở chiều rộng 320, 390 và 1440 px. Cả ba trang vừa khung và không cuộn ngang toàn trang.
- Chưa kiểm tra trực tiếp trong phiên Edge đang đăng nhập của người dùng.

### 2026-11-20 · Căn giữa các khung hẹp

- Thêm `margin-inline: auto` cho `.form-panel` trong `site.css` và tăng phiên bản URL CSS trong `base.html`. Áp dụng cho hồ sơ, thông tin đơn hàng và các biểu mẫu nội bộ dùng chung lớp này.
- `manage.py check` thành công. Django đang chạy trả CSS mới với HTTP 200. Đo trong Edge ở 390 và 1920 px cho thấy tâm khung hồ sơ và thông tin đơn hàng trùng với tâm khung tiêu đề. Không còn bước kiểm thử bắt buộc đang chờ.

### 2026-11-20 · Hiển thị số thiết bị trong bộ lọc tồn kho

- Cập nhật `views.py` và `thiet_bi.html` để hiển thị số thiết bị theo từ khóa và danh mục đã lọc. Có bốn lựa chọn Mọi mức tồn, Tồn đủ, Tồn thấp và Hết hàng. Tồn thấp bao gồm từ 0 đến 5, đồng nhất với trang tổng quan.
- Cập nhật dữ liệu khởi tạo trong `QuanLyThietBiDienTuThongMinh.sql` để thiết bị mẫu `SP030` có tồn kho bằng 0. Database đã có chỉ dùng tồn kho hiện tại khi lọc.
- `manage.py check --database default` và `manage.py kiem_tra_mysql` thành công trên MySQL 8.4.13 tách biệt. Đã kiểm tra dữ liệu mẫu mới và tồn kho mẫu trước đây, đối chiếu số lượng ở từng bộ lọc, thử kết hợp từ khóa và danh mục, phân trang và kết quả trống. Tồn kho trước và sau các yêu cầu lọc giống nhau.
- Chưa đối chiếu tồn kho trong Workbench đang dùng. Không cần chạy lại SQL để dùng bộ lọc mới.

### 2026-11-23 · Khôi phục khởi động web trên Windows

- Windows Application Control chặn tệp `_mysql.cp314-win_amd64.pyd` của `mysqlclient`. Đổi `requirements.txt` và `config/config/settings.py` sang MySQL Connector/Python ở chế độ Python thuần. Đã cài phiên bản 9.7.0 vào Python mà lệnh `py` sử dụng.
- `manage.py check`, `check --database default` và `kiem_tra_mysql` thành công trên MySQL 8.4.13 tách biệt. Đã nạp SQL của dự án, đọc đủ 9 bảng, chạy server và nhận HTTP 200 khi mở trang đăng nhập. Đã đối chiếu bản ghi trước và sau khi đăng nhập bằng tài khoản mẫu và lưu phiếu nhập. Mật khẩu mẫu được băm, số phiếu tăng 1 và tồn kho tăng 2.
- MySQL Workbench ở cổng 3306 đã phản hồi qua driver mới. Xác thực với database đang dùng cần nhập mật khẩu MySQL trong terminal.

### 2026-11-23 · Làm mới giao diện theo đề tài thiết bị điện tử

- Cập nhật `config/home/static/home/site.css` và `base.html` với tông xanh đêm, xanh điện, họa tiết lưới và phiên bản URL CSS mới. Khu vực khách hàng dùng tông xanh sáng với thanh điều hướng ngang.
- Chỉnh `dang_nhap.html` để tái sử dụng ảnh máy tính từ danh mục. Chỉnh `home.html` và `thiet_bi.html` để phân biệt hết hàng bằng màu đỏ và tồn thấp bằng màu vàng, cùng với số lượng.
- `manage.py check --database default` và `manage.py kiem_tra_mysql` thành công với MySQL tách biệt. Đã kiểm tra bảy trang và trạng thái hiển thị trong Edge ở 390 và 1440 px. Ảnh đăng nhập tải được, biểu mẫu hẹp vẫn ở giữa, và bảng rộng trên điện thoại cuộn trong khung riêng.
- Chưa kiểm tra trực tiếp trong phiên web đang mở của người dùng.

### 2026-11-27 · Chỉnh nút quản lý và vùng bấm thiết bị

- Cập nhật `site.css`, `base.html`, `thiet_bi.html`, `home.html`, `chi_tiet_thiet_bi.html`, `bieu_mau.html` và `xoa_thiet_bi.html`. Thêm kiểu viền và chữ cho các nút, mở chi tiết khi bấm vào ảnh hoặc cả dòng thiết bị, và giữ nút Sửa hoạt động riêng. Tăng phiên bản URL CSS để trình duyệt tải tệp mới.
- `py .\config\manage.py check` thành công. Dựng các template Django với dữ liệu mẫu và kiểm tra bằng Edge ở 1440 px và 390 px. Đã thử vùng bấm ở ảnh, ô danh mục và giá, nút Sửa, thứ tự phím Tab, dòng tồn thấp trên tổng quan và màn hình xác nhận xóa. Bảng rộng cuộn trong khung riêng ở 390 px.
- Chưa kiểm tra trong phiên web đang đăng nhập của người dùng. Thay đổi nằm ở template và CSS.

### 2026-11-30 · Mở rộng bộ lọc thiết bị

- Cập nhật `views.py` và `thiet_bi.html` để lọc theo nhà cung cấp, trạng thái kinh doanh và sắp xếp theo giá hoặc tồn kho. `manage.py check` và kiểm tra tải template thành công. Chưa kiểm thử truy vấn trên MySQL thực tế ở lượt này.

### 2026-12-01 · Đối chiếu chức năng và cải thiện tra cứu

- Cập nhật `views.py`, `nhap_kho.html`, `don_hang.html` và `bao_cao.html` để tìm phiếu nhập, lọc đơn nội bộ và giải thích cách tính báo cáo. `manage.py check` và kiểm tra tải template thành công. Chưa kiểm thử truy vấn trên MySQL thực tế ở lượt này.

### 2026-12-01 · Quản lý tài khoản nội bộ

- Thêm biểu mẫu, URL, view và `tai_khoan.html` để Admin tạo, sửa, khóa hoặc mở khóa tài khoản nội bộ. Mật khẩu mới được băm. `manage.py check` và `kiem_tra_mysql` thành công trên MySQL tách biệt. Đã thử tạo, khóa tài khoản, ngăn Admin tự bỏ quyền và trả 403 với nhân viên. Chưa xác thực trên Workbench.

### 2026-12-01 · Bảo hành, serial và IMEI, đổi trả, phiếu xuất kho

- Thêm sáu bảng trong `QuanLyThietBiDienTuThongMinh.sql`, model, lệnh `cap_nhat_kho`, luồng nghiệp vụ và các template liên quan. Cập nhật trang thiết bị, đơn hàng, điều hướng và báo cáo. Trang tổng quan giảm 2 truy vấn.
- Đã kiểm thử trên MySQL tách biệt với 15 bảng. Nâng cấp hai lần giữ nguyên dữ liệu chín bảng cũ. Đã thử xuất đồng thời, gửi lại biểu mẫu, hoàn tác đơn thiếu hàng, bảo hành, đổi trả và phân quyền. Còn chờ áp dụng trên Workbench và kiểm tra trực quan trong trình duyệt.

### 2026-12-01 · Hợp nhất hướng dẫn và phụ thuộc

- Đối chiếu hai bản `AGENTS.md` giống nhau, giữ nhật ký cũ, bổ sung các lượt thay đổi còn thiếu và cập nhật hướng dẫn theo schema 15 bảng. Dùng `requirements.txt` làm danh sách cài đặt duy nhất trong dự án, bỏ bản trùng `requirements1.txt` và khai báo `sqlparse` cho lệnh nâng cấp.
- Sửa `cap_nhat_kho.py` để xác nhận khối SQL có đủ hai mốc và nội dung trước khi mở con trỏ MySQL. `pip check`, `manage.py check --database default` và `kiem_tra_mysql` thành công. Chạy nâng cấp hai lần trên MySQL tách biệt giữ nguyên từng bản ghi. Các tình huống thiếu mốc hoặc khối rỗng đều bị từ chối trước khi thực thi SQL.
- Chưa chạy nâng cấp trên Workbench đang dùng. Bản đối chiếu trong thư mục ngoài dự án được giữ nguyên.

### 2026-12-01 · Giữ cấu trúc trong 9 bảng

- Bỏ sáu lệnh tạo bảng hậu mãi trong `QuanLyThietBiDienTuThongMinh.sql`. Dùng cột phân loại và các cột liên kết bổ sung trên bảng `phieu_nhap` cho phiếu xuất, serial và IMEI, đổi trả và bảo hành. Cập nhật `models.py`, `kho.py`, `cap_nhat_kho.py` và `kiem_tra_mysql.py` để đọc và ghi theo loại chứng từ.
- `manage.py check --database default` và `kiem_tra_mysql` thành công trên MySQL 8.4.13 tách biệt. Cài mới và nâng cấp đều có đúng 9 bảng. Đã đối chiếu toàn bộ dữ liệu ở các cột cũ trước và sau nâng cấp, chạy lại lệnh và xác nhận ba phiếu nhập mẫu giữ nguyên.
- Đã kiểm thử bốn chức năng, xuất đồng thời, gửi lại biểu mẫu, hủy đơn, CSRF và phân quyền. Đã thử lập phiếu nhập mới và kiểm tra trang nhập kho, báo cáo nhập và báo cáo xuất phân biệt đúng từng loại. Chưa thay đổi database Workbench đang dùng.

### 2026-12-08 · Bổ sung quản lý danh mục và danh bạ

- Theo yêu cầu đối chiếu phần mềm quản lý thiết bị và không sửa SQL, bổ sung thêm, sửa, tìm danh mục, nhà cung cấp, khách hàng. Cập nhật `forms.py`, `views.py`, `urls.py`, `danh_muc.html`, `nha_cung_cap.html` và `khach_hang.html`. Không bổ sung xóa để tránh làm mất dữ liệu liên quan.
- `manage.py check` và `kiem_tra_mysql` thành công trên MySQL 8.4.13 tách biệt nạp từ SQL hiện tại, đủ 9 bảng. Đối chiếu số bản ghi trước/sau; đã thử thêm, sửa cả ba loại, danh mục trùng, tìm kiếm và khách hàng truy cập bị từ chối. Dữ liệu thử chỉ ghi trên MySQL tách biệt; máy chủ thử đã tắt và dữ liệu thử còn trong thư mục tạm.
- Chưa kiểm tra trực quan hoặc ghi dữ liệu trên MySQL Workbench của người dùng. Website chưa có tạo đơn bán hàng từ giao diện, xuất báo cáo và đổi mật khẩu cá nhân.

### 2026-12-08 · Hỗ trợ nhập lại mật khẩu MySQL khi lỗi 1045

- Cập nhật `config/manage.py`: kiểm tra kết nối trước các lệnh dùng MySQL; nếu MySQL từ chối đăng nhập trong terminal, cho nhập lại mật khẩu tối đa ba lần. Không thay đổi SQL hoặc mật khẩu MySQL; môi trường không tương tác tiếp tục báo lỗi.
- `manage.py check` và `kiem_tra_mysql` thành công trên MySQL tách biệt. Đã thử mật khẩu sai rồi nhập lại mật khẩu đúng và kết nối thành công. Máy chủ thử đã tắt.
- Chưa xác thực với MySQL Workbench đang dùng; cần mật khẩu thực tế của người dùng.

### 2026-12-08 · Tự kiểm thử các màn hình và đơn hàng

- Theo yêu cầu tự demo, kiểm thử bằng Django test client và MySQL 8.4.13 tách biệt, không ghi vào Workbench. Kiểm tra 24 trang nội bộ, đăng nhập khách hàng, quyền xem đơn và quyền quản trị tài khoản.
- Trên dữ liệu thử, hoàn thành đơn số 2 làm tồn sản phẩm số 10 giảm từ 45 xuống 43; hủy đơn trả lại 45. Các trang đã thử trả HTTP 200; khách không xem được đơn khách khác (404) và không vào được quản lý tài khoản (403).
- Không phát hiện lỗi trong các tình huống trên nên không sửa code. Máy chủ MySQL thử đã tắt. Chưa kiểm tra trực quan hoặc xác thực database Workbench của người dùng; lỗi thiếu cột `phieu_nhap.loai` ở Workbench cần chạy `cap_nhat_kho`.

### 2026-12-08 · Quay lại bản trước khi thêm xuất kho và hậu mãi

- Theo yêu cầu quay lại bản trước khi thêm chức năng, gỡ phiếu xuất, serial/IMEI, đổi trả, bảo hành và thao tác hoàn thành hoặc hủy đơn gắn với phiếu xuất. Khôi phục bảng `phieu_nhap` trong tệp SQL và model `PhieuNhap` về cấu trúc trước đó. Cập nhật `views.py`, `urls.py`, các template liên quan, `manage.py` và `requirements.txt`. Lưu các tệp nghiệp vụ đã gỡ và bản SQL trước sửa trong `.venv/backup-kho-hau-mai-2026-12-08.zip`.
- `manage.py check --database default` và `kiem_tra_mysql` thành công trên MySQL 8.4.13 tách biệt. Kiểm tra `runserver` trả HTTP 200 khi bảng `phieu_nhap` chưa có cột `loai`. Đã thử đăng nhập, báo cáo, tra cứu đơn, quản lý tài khoản, danh bạ và lưu phiếu nhập. Kiểm tra trên schema từng nâng cấp xác nhận chỉ phiếu nhập xuất hiện trong danh sách và báo cáo. Lưu phiếu tăng tồn đúng số lượng, giữ nguyên các phiếu cũ và bản ghi serial thử.
- Chưa xác thực với database Workbench đang dùng. Có thể chạy web với schema 9 bảng hiện tại mà không cần lệnh nâng cấp.

### 2026-12-08 · Sửa lỗi kết nối, tài khoản và lịch sử nhập kho

- Theo yêu cầu sửa lỗi web, cập nhật `config/manage.py` và `config/config/settings.py` để `check --database default` dùng cùng cấu hình và cách hỏi mật khẩu với `runserver`. Cập nhật `config/home/middleware.py` để trang hiển thị thông báo HTTP 503 khi MySQL mất kết nối.
- Cập nhật `config/home/views.py` để giữ mật khẩu khi đổi tên tài khoản mẫu và lọc chứng từ cũ khỏi lịch sử nhập trên trang chi tiết thiết bị. Cập nhật `config/home/forms.py` để dùng đúng kiểu hiển thị cho ô Đang hoạt động.
- `manage.py check`, `check --database default` và `kiem_tra_mysql` thành công trên MySQL 8.4.13 tách biệt với đủ 9 bảng. Đã kiểm tra 22 lượt mở URL nội bộ, đăng nhập và phân quyền khách hàng, đổi tên và mật khẩu tài khoản mẫu, lỗi kết nối 2003 và lỗi xác thực 1045. Đối chiếu bản ghi trước và sau khi lưu cho thấy phiếu tăng 1, tồn kho tăng từ 25 lên 27 và chứng từ cũ vẫn được lưu.
- Đã thử nhập lại mật khẩu sau lỗi 1045. `runserver` trả HTTP 200 cho trang đăng nhập, CSS của dự án và ảnh sản phẩm mẫu. Các máy chủ thử đã được tắt.
- Chưa xác thực với database Workbench đang dùng vì phiên chạy chưa có mật khẩu MySQL. Chưa kiểm tra bố cục trực quan trong trình duyệt.

### 2026-12-08 · Báo cáo bán hàng, nhập hàng và tải CSV

- Đối chiếu tính năng báo cáo của [KiotViet](https://www.kiotviet.vn/huong-dan-su-dung-kiotviet/huong-dan-bao-cao/bao-cao-hang-hoa/) và [Zoho Inventory](https://www.zoho.com/us/inventory/help/reports/sales-reports.html). Bổ sung báo cáo bán theo thiết bị từ đơn hoàn thành, báo cáo nhập theo nhà cung cấp, tải CSV báo cáo và tồn kho theo bộ lọc hiện hành. Tất cả số liệu lấy từ các bảng hiện có.
- Cập nhật `views.py`, `forms.py`, `models.py` và các template `bao_cao.html`, `thiet_bi.html`, `nhap_kho.html`, `bang_phieu_nhap.html`, `chi_tiet_don_hang.html`. Bổ sung lọc phiếu nhập theo nhà cung cấp, khoảng ngày và mã phiếu, xem chung hàng sắp hết và hết hàng, cùng cột thành tiền trên phiếu nhập và đơn hàng.
- `manage.py check`, `check --database default` và `kiem_tra_mysql` thành công trên MySQL 8.4.13 tách biệt nạp từ tệp SQL của dự án. Đã thử số liệu bán và nhập theo ngày, CSV tiếng Việt, dữ liệu trống, ngày sai, các bộ lọc kết hợp và phân quyền nội bộ. Đối chiếu dữ liệu trước và sau thao tác trên cả 9 bảng cho kết quả giống nhau.
- Giữ nguyên tệp SQL và dữ liệu Workbench đang dùng. Bản web đang mở trên Edge yêu cầu đăng nhập lại, nên chưa kiểm tra trực quan báo cáo trong phiên đó.

### 2026-12-08 · Đưa báo cáo và số liệu nghiệp vụ lên Tổng quan

- Sau phản hồi các thay đổi khó thấy, cập nhật `views.py`, `home.html` và `bao_cao.html`. Tổng quan có nút mở báo cáo, số đơn chờ xác nhận, tổng tiền đơn hoàn thành và số phiếu nhập. Mỗi thẻ dẫn tới trang tương ứng. Báo cáo có liên kết ở đầu trang đến hai bảng mới.
- Đã xác nhận máy chủ trên cổng 8000 phục vụ tệp từ đúng thư mục dự án và đã tự tải lại. Trang đăng nhập trên máy chủ đó trả HTTP 200. `manage.py check`, `check --database default` và `kiem_tra_mysql` thành công. Với dữ liệu SQL mẫu trên MySQL tách biệt, Tổng quan hiển thị 1 đơn chờ, 889.000 ₫ tiền đơn hoàn thành và 3 phiếu nhập. Đã kiểm tra liên kết, tải CSV và quyền admin, nhân viên, khách hàng.
- Giữ nguyên SQL. Chưa xác nhận trang sau đăng nhập trên phiên web đang dùng.

### 2026-12-08 · Tối ưu giao diện và luồng nhập kho

- Cập nhật `home.html`, `thiet_bi.html`, `base.html`, `dieu_huong.html`, `site.css` và thêm `site.js`. Tổng quan có tìm thiết bị, nút tạo phiếu và thao tác nhập nhanh tại cảnh báo tồn. Danh sách thiết bị có nút lọc tồn với số kết quả và bộ lọc nâng cao thu gọn. Menu nội bộ trên điện thoại có nút mở.
- Cập nhật `views.py`, `urls.py`, `bang_phieu_nhap.html` và thêm `chi_tiet_phieu_nhap.html`. Nhập kho từ thiết bị điền sẵn thiết bị và nhà cung cấp, cho phép đổi nhà cung cấp trước khi lưu. Mã phiếu trong các bảng dẫn đến trang chi tiết. Sau khi lưu, web mở đúng phiếu vừa tạo.
- `manage.py check`, `check --database default` và `kiem_tra_mysql` thành công trên MySQL 8.4.13 tách biệt. Đã kiểm tra bộ lọc, CSV, phiếu cũ, trang 404, CSRF và quyền khách hàng. Mỗi lượt lưu hợp lệ tạo 1 phiếu và tăng tồn đúng 2 đơn vị trên dữ liệu thử. Đã kiểm tra trực quan Tổng quan và Thiết bị trong Edge, gồm bố cục máy tính và khung 390 px, thao tác mở menu và bộ lọc nâng cao.
- Giữ nguyên SQL. CSS và JavaScript trả HTTP 200 trên máy chủ đang dùng. Phiên web tại cổng 8000 yêu cầu đăng nhập lại nên phần sau đăng nhập đã được xác nhận trên bản thử.

### 2026-12-08 · Làm mới trang báo cáo

- Cập nhật `bao_cao.html`, `site.css`, `base.html` và `views.py`. Tổ chức các chỉ số kinh doanh thành nhóm thẻ, thêm biểu đồ thanh số lượng bán theo thiết bị và tỷ lệ đơn theo trạng thái, chọn nhanh toàn bộ hoặc 7 và 30 ngày, lối tắt tới từng phần và hai nút CSV ở đầu. Thêm `templatetags/dinh_dang_bao_cao.py` để hiển thị số tiền trong báo cáo với dấu phân cách tiếng Việt.
- `manage.py check`, `check --database default` và `kiem_tra_mysql` thành công trên MySQL 8.4.13 tách biệt. Đã đối chiếu các thanh biểu đồ và CSV với dữ liệu mẫu, thử khoảng ngày có dữ liệu, không có dữ liệu và ngày kết thúc sai, xác nhận tồn hiện tại giữ nguyên theo kỳ lọc, quyền nội bộ đúng và bản ghi trong cả 9 bảng giữ nguyên trong các thao tác báo cáo.
- Đã xem bố cục máy tính và khung 390 px bằng Edge, thử lối tắt trên khung hẹp. Tệp SQL giữ nguyên. CSS mới trả HTTP 200 trên máy chủ cổng 8000. Giao diện sau đăng nhập được xác nhận bằng bản thử với dữ liệu mẫu.

### 2026-12-10 · Quay demo bộ lọc tồn kho

- Quay thao tác từ Tổng quan sang Thiết bị, lọc Sắp hết hàng, Hết hàng, Sắp hết hoặc hết hàng rồi bỏ lọc. Xuất `Review-3T-Loc-ton-kho.mp4` có phụ đề tiếng Việt và tệp `Review-3T-Loc-ton-kho.srt` riêng.
- Chạy `manage.py check --database default` và `manage.py kiem_tra_mysql` trên MySQL 8.4.13 tách biệt với 9 bảng. Số thiết bị lần lượt là 30 tổng, 27 còn hàng, 2 sắp hết, 1 hết hàng và 3 trong nhóm cảnh báo. Hai trường hợp sắp hết được tạo riêng cho bản demo.
- Đã giải mã toàn bộ video 34,8 giây và xem khung hình của cả 6 đoạn phụ đề. Video dùng dữ liệu thử, không chỉnh mã ứng dụng, tệp SQL hoặc dữ liệu Workbench. Không còn phần kiểm thử đang chờ.

### 2026-12-10 · Dựng video nộp mục 5 có phần trình bày code

- Xuất `Muc-5-Gioi-thieu-va-code-Loc-ton-kho.mp4` và tệp SRT cùng tên. Video giới thiệu đồ án 3T, trình bày các đoạn mã trong `views.py` và `thiet_bi.html`, rồi phát clip demo theo dữ liệu thử. Không sửa mã ứng dụng hoặc SQL.
- Đã giải mã toàn bộ video 112,8 giây, kiểm tra khung hình ở phần giới thiệu, từng đoạn code, demo và kết quả. Tệp SRT gồm 13 đoạn liền nhau và kết thúc đúng thời lượng video.
- Người dùng chọn tự đăng YouTube và nộp link.

### 2026-12-10 · Thêm luồng bán hàng cho công ty 3T

- Theo yêu cầu chỉnh web cho nghiệp vụ quản lý của công ty, thêm lập đơn nhiều thiết bị, hoàn thành và hủy đơn đang chờ. Thêm `ban_hang.py`, `them_don_hang.html`, `dong_don_hang.html`. Cập nhật `forms.py`, `views.py`, `urls.py`, `site.js`, `base.html`, `don_hang.html` và `chi_tiet_don_hang.html`. Dùng các bảng hiện có trong tệp SQL.
- `manage.py check --database default` và `manage.py kiem_tra_mysql` thành công trên MySQL 8.4.13 tách biệt, đủ 9 bảng. Đối chiếu đơn, chi tiết và tồn kho trước và sau khi tạo, hoàn thành và hủy. Đã thử đơn thiếu tồn, gộp thiết bị trùng, giữ đơn giá, CSRF, quyền khách hàng, bấm hoàn thành đồng thời và hai đơn cạnh tranh cùng tồn kho. Trang báo cáo và CSV bán hàng đọc được dữ liệu mới.
- Đã kiểm tra trong Edge ở 390 và 1440 px, thêm dòng thiết bị, tạo và hoàn thành đơn có hai thiết bị. Chưa thao tác trên database Workbench của người dùng.

### 2026-12-10 · Giới hạn web trong 14 chức năng quản lý thiết bị nội bộ

- Theo danh sách chức năng người dùng chốt, gỡ các đường dẫn bán hàng, nhập kho và cổng khách hàng. Chỉnh đăng nhập, đổi mật khẩu, phân quyền, tổng quan, thiết bị, danh bạ, tài khoản và báo cáo. Thêm danh bạ thương hiệu và phòng ban, hồ sơ cấp phát và thu hồi, theo dõi thời hạn bảo hành, lịch sử bảo trì và nhật ký thao tác. Cập nhật `models.py`, `forms.py`, `views.py`, `urls.py`, `middleware.py`, `site.js` và các template; thêm `van_hanh.py` và `nhat_ky.py`.
- Cập nhật `QuanLyThietBiDienTuThongMinh.sql`, `manage.py`, `kiem_tra_mysql.py` và thêm `cap_nhat_noi_bo.py`. Cấu trúc mới có 15 bảng, bao gồm 9 bảng cũ được giữ dữ liệu, và cột liên kết hãng sản xuất. Bổ sung `requirements.txt` với các phiên bản đã chạy kiểm thử.
- `manage.py check --database default` và `kiem_tra_mysql` thành công trên MySQL 8.4.13 tách biệt. Cài mới và nâng cấp lặp lại đều đọc đủ 15 bảng; so sánh tất cả các cột cũ cho thấy dữ liệu gốc giữ nguyên. Đã thử phân quyền, CSRF, đổi mật khẩu và hết hiệu lực phiên cũ, quản lý danh bạ và thiết bị, cấp phát cạnh tranh với bảo trì, thu hồi lặp lại, ngày bảo hành, nhật ký, tổng quan và báo cáo CSV. Đã kiểm tra tám màn hình trong Edge ở 390 và 1440 px và bàn giao, thu hồi qua giao diện.
- Còn chờ chạy `py .\config\manage.py cap_nhat_noi_bo` trên Workbench thực tế bằng mật khẩu kết nối của người dùng.

Tài liệu tham chiếu [Django với database có sẵn](https://docs.djangoproject.com/en/5.2/howto/legacy-databases/), [cấu hình MySQL của Django](https://docs.djangoproject.com/en/5.2/ref/databases/#mysql-notes) và [Bootstrap 5.3](https://getbootstrap.com/docs/5.3/getting-started/introduction/).


### 2026-12-10 · Hoàn thiện Chương 4 và thống nhất báo cáo Word

- Dùng bản báo cáo có thời điểm cập nhật mới hơn làm nền. Tạo `K23CNT3-TranThanhTung-2310900115-BaoCao-HoanThien.docx` trong thư mục dự án. Đồng bộ tóm tắt, phạm vi, Chương 2–4, kết luận và phụ lục với 14 chức năng quản lý nội bộ, hai vai trò và lược đồ 15 bảng. Bổ sung sáu ảnh giao diện từ dữ liệu mẫu, 11 ca kiểm thử, mục lục và danh mục bảng, hình có số trang.
- Chạy lại `manage.py check --database default`, `manage.py kiem_tra_mysql` và bộ kiểm thử nghiệp vụ trên MySQL 8.4.13 tách biệt. Xác nhận 11 ca trích trong báo cáo đạt, nâng cấp lặp lại giữ dữ liệu lịch sử. Đã kết xuất và rà soát bố cục 38 trang bằng LibreOffice, đối chiếu 69 liên kết và số trang trong các danh mục.
- Giữ các bản Word nguồn, mã ứng dụng và SQL. Ngày ký ở lời cảm ơn để sinh viên điền theo ngày ký thực tế. Các kết quả trong báo cáo dùng môi trường thử nghiệm tách biệt.


### 2026-12-10 · Viết lại riêng Chương 4

- Tạo `K23CNT3-TranThanhTung-2310900115-BaoCao-SuaChuong4.docx` từ bản Word đã hoàn thiện. Viết lại phần triển khai, giải thích số liệu trên ảnh và cách kiểm thử. Giữ sáu ảnh và 11 kết quả kiểm thử đã xác nhận ở lượt trước.
- Đã kết xuất lại 38 trang và đối chiếu 69 số trang tham chiếu. Rà soát sáu trang có thay đổi, giữ bảng kiểm thử bảo hành và báo cáo trên cùng một trang. Giữ bản gốc và bản hoàn thiện trước đó. Không còn kiểm tra tài liệu đang chờ.

### 2026-12-11 · Khôi phục bản web 9 bảng có bán hàng và nhập kho

- Khôi phục SQL và mã Django từ bản lưu ngay trước lượt chuyển sang 14 chức năng nội bộ ngày 10/12. Khôi phục `ban_hang.py`, biểu mẫu, URL, model, view, giao diện bán hàng và cổng khách hàng, cùng lệnh kiểm tra 9 bảng. Gỡ các mô-đun, lệnh nâng cấp và template chỉ dùng cho bản nội bộ. Cập nhật lại hướng dẫn chạy ở đầu tệp và sửa chú thích mật khẩu mẫu trong SQL cho khớp dữ liệu.
- `manage.py check`, `manage.py check --database default` và `manage.py kiem_tra_mysql` thành công trên MySQL 8.4 tách biệt. Kiểm thử đăng nhập, tạo và hoàn thành đơn nhiều thiết bị, hủy đơn, hai đơn cạnh tranh tồn kho, nhập kho, báo cáo CSV và quyền khách hàng. Đối chiếu xác nhận mỗi lần nhập tạo đúng một phiếu và tăng đúng hai đơn vị, giữ nguyên các phiếu cũ. Trên schema thử có 15 bảng, web đọc được 9 bảng nghiệp vụ, nhập kho thành công và giữ nguyên hồ sơ bảo hành thử.
- Lưu các tệp bị thay thế hoặc gỡ trong `.venv/backup-web-15-bang-2026-12-11.zip`. Giữ tài liệu Word và dữ liệu Workbench hiện có. Còn chờ xác thực với MySQL Workbench bằng mật khẩu kết nối của người dùng.

### 2026-12-11 · Tổ chức web theo quy trình kho của công ty 3T

- Cập nhật `views.py`, `forms.py`, `models.py`, `ban_hang.py` và các template Tổng quan, Thiết bị, Xuất kho, Báo cáo cùng các đoạn HTML dùng chung. Ưu tiên Tồn kho, Nhập kho, Xuất kho và Báo cáo kho trong menu. Bổ sung phiếu nhập và phiếu xuất lập gần đây trên Tổng quan, lịch sử xuất theo mã thiết bị, nút lập phiếu điền sẵn thiết bị, bộ lọc phiếu theo mã, thiết bị, trạng thái và ngày lập, cùng CSV xuất kho.
- `manage.py check --database default` và `manage.py kiem_tra_mysql` thành công trên MySQL 8.4.13 tách biệt nạp từ SQL hiện tại, đủ 9 bảng. Đã thử lập, xác nhận, hủy phiếu, thiếu tồn, hai lượt xác nhận đồng thời, bộ lọc kết hợp, quyền khách hàng và ba CSV. Đối chiếu phiếu nhập, phiếu xuất, chi tiết và tồn kho. Một lần nhập tăng đúng hai đơn vị, phiếu chờ xuất không làm đổi tồn, hai lần xác nhận cùng phiếu chỉ trừ tồn một lần, các thao tác xem và tải báo cáo giữ nguyên bản ghi.
- Giữ tệp SQL và dữ liệu Workbench. Đã kiểm tra nội dung HTML qua Django test client. Còn chờ kiểm tra trực quan trên phiên web đang dùng và xác thực với MySQL Workbench.

### 2026-12-11 · Bổ sung dữ liệu mẫu cho 9 bảng

- Mở rộng khối `INSERT INTO` trong `QuanLyThietBiDienTuThongMinh.sql`. Thêm 3 danh mục, 3 nhà cung cấp, 3 khách hàng, 3 tài khoản đã băm mật khẩu, 6 mã thiết bị, 2 ảnh minh họa, 6 phiếu xuất, 11 dòng chi tiết và 7 phiếu nhập. Có phiếu chờ xuất, đã xuất, đã hủy và mã sắp hết hoặc hết hàng. Ngày chứng từ bổ sung tính theo ngày nạp dữ liệu.
- `manage.py check --database default` và `manage.py kiem_tra_mysql` thành công sau khi nạp SQL trên MySQL 8.4.13 tách biệt. Đối chiếu cả 9 bảng với bản mẫu cũ, tổng tiền từng phiếu, đường dẫn ảnh và tồn của 6 mã mới. Đã thử đăng nhập ba tài khoản mới, quyền xem phiếu, bộ lọc tồn và CSV. Xác nhận phiếu mẫu số 8 làm tồn `SP032` giảm từ 3 xuống 1 trên môi trường thử.
- Tệp SQL vẫn dùng để khởi tạo database mẫu mới. Chưa nạp dữ liệu vào database Workbench đang dùng.
