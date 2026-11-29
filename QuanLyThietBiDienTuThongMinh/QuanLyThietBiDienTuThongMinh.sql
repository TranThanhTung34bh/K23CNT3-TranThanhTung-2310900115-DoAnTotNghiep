-- Quản lý thiết bị điện tử 3T (MySQL 8).
-- Chạy một lần để tạo cơ sở dữ liệu mẫu mới.

-- 1. Tạo cơ sở dữ liệu và các bảng
CREATE DATABASE quanly_thietbi_3t
CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE quanly_thietbi_3t;

CREATE TABLE danh_muc (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ten_danh_muc VARCHAR(120) NOT NULL UNIQUE,
    mo_ta VARCHAR(255)
) ENGINE=InnoDB;

CREATE TABLE nha_cung_cap (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ten_nha_cung_cap VARCHAR(150) NOT NULL,
    so_dien_thoai VARCHAR(20),
    email VARCHAR(120),
    dia_chi VARCHAR(255)
) ENGINE=InnoDB;

CREATE TABLE khach_hang (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ho_ten VARCHAR(120) NOT NULL,
    so_dien_thoai VARCHAR(20),
    email VARCHAR(120) UNIQUE,
    dia_chi VARCHAR(255),
    ngay_tao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE tai_khoan (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ten_dang_nhap VARCHAR(80) NOT NULL UNIQUE,
    mat_khau_hash VARCHAR(255) NOT NULL,
    vai_tro ENUM('admin', 'nhan_vien', 'khach_hang') NOT NULL DEFAULT 'khach_hang',
    khach_hang_id INT UNIQUE,
    hoat_dong BOOLEAN NOT NULL DEFAULT TRUE,
    FOREIGN KEY (khach_hang_id) REFERENCES khach_hang(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE san_pham (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ma_san_pham VARCHAR(30) NOT NULL UNIQUE,
    ten_san_pham VARCHAR(180) NOT NULL,
    danh_muc_id INT NOT NULL,
    nha_cung_cap_id INT,
    thuong_hieu VARCHAR(100),
    mo_ta TEXT,
    thong_so_ky_thuat TEXT,
    gia DECIMAL(15, 2) NOT NULL,
    so_luong INT NOT NULL DEFAULT 0,
    anh_dai_dien VARCHAR(255) NOT NULL,
    trang_thai ENUM('dang_ban', 'ngung_ban') NOT NULL DEFAULT 'dang_ban',
    ngay_tao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (danh_muc_id) REFERENCES danh_muc(id),
    FOREIGN KEY (nha_cung_cap_id) REFERENCES nha_cung_cap(id),
    CHECK (gia >= 0),
    CHECK (so_luong >= 0)
) ENGINE=InnoDB;

CREATE TABLE anh_san_pham (
    id INT AUTO_INCREMENT PRIMARY KEY,
    san_pham_id INT NOT NULL,
    duong_dan VARCHAR(255) NOT NULL,
    mo_ta VARCHAR(255),
    FOREIGN KEY (san_pham_id) REFERENCES san_pham(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE don_hang (
    id INT AUTO_INCREMENT PRIMARY KEY,
    khach_hang_id INT NOT NULL,
    ngay_dat TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    tong_tien DECIMAL(15, 2) NOT NULL DEFAULT 0,
    trang_thai VARCHAR(30) NOT NULL DEFAULT 'cho_xac_nhan',
    dia_chi_giao VARCHAR(255),
    ghi_chu VARCHAR(255),
    FOREIGN KEY (khach_hang_id) REFERENCES khach_hang(id),
    CHECK (tong_tien >= 0)
) ENGINE=InnoDB;

CREATE TABLE chi_tiet_don_hang (
    id INT AUTO_INCREMENT PRIMARY KEY,
    don_hang_id INT NOT NULL,
    san_pham_id INT NOT NULL,
    so_luong INT NOT NULL,
    don_gia DECIMAL(15, 2) NOT NULL,
    FOREIGN KEY (don_hang_id) REFERENCES don_hang(id) ON DELETE CASCADE,
    FOREIGN KEY (san_pham_id) REFERENCES san_pham(id),
    CHECK (so_luong > 0),
    CHECK (don_gia >= 0)
) ENGINE=InnoDB;

CREATE TABLE phieu_nhap (
    id INT AUTO_INCREMENT PRIMARY KEY,
    san_pham_id INT NOT NULL,
    nha_cung_cap_id INT NOT NULL,
    so_luong_nhap INT NOT NULL,
    gia_nhap DECIMAL(15, 2) NOT NULL,
    ngay_nhap TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ghi_chu VARCHAR(255),
    FOREIGN KEY (san_pham_id) REFERENCES san_pham(id),
    FOREIGN KEY (nha_cung_cap_id) REFERENCES nha_cung_cap(id),
    CHECK (so_luong_nhap > 0),
    CHECK (gia_nhap >= 0)
) ENGINE=InnoDB;

-- 2. Thêm dữ liệu mẫu
START TRANSACTION;

INSERT INTO danh_muc (id, ten_danh_muc, mo_ta) VALUES
    (1, 'Camera thông minh', 'Camera giám sát kết nối Wi-Fi'),
    (2, 'Đèn thông minh', 'Đèn điều khiển bằng điện thoại'),
    (3, 'Ổ cắm thông minh', 'Ổ cắm điều khiển từ xa'),
    (4, 'Khóa cửa thông minh', 'Khóa vân tay và mã số'),
    (5, 'Cảm biến thông minh', 'Cảm biến cửa, nhiệt độ và chuyển động'),
    (6, 'Loa thông minh', 'Loa và trợ lý giọng nói'),
    (7, 'Điện thoại thông minh', 'Điện thoại chạy hệ điều hành iOS hoặc Android'),
    (8, 'Laptop', 'Máy tính xách tay cho học tập và làm việc'),
    (9, 'Máy tính để bàn', 'Máy tính PC văn phòng và PC gaming'),
    (10, 'Máy tính bảng', 'Máy tính bảng chạy iPadOS hoặc Android'),
    (11, 'Đồng hồ thông minh', 'Đồng hồ kết nối điện thoại'),
    (12, 'Smart TV', 'Tivi có kết nối Internet và ứng dụng thông minh'),
    (13, 'Thiết bị mạng', 'Router Wi-Fi và hệ thống Wi-Fi Mesh'),
    (14, 'Phụ kiện điện tử', 'Chuột, bàn phím và phụ kiện máy tính');

INSERT INTO nha_cung_cap (id, ten_nha_cung_cap, so_dien_thoai, email, dia_chi) VALUES
    (1, 'Nhà cung cấp Thiết Bị Việt', '0900000001', 'thietbiviet@example.com', 'Hà Nội'),
    (2, 'Nhà cung cấp Smart Home', '0900000002', 'smarthome@example.com', 'TP. Hồ Chí Minh'),
    (3, 'Nhà cung cấp Công Nghệ 3T', '0900000003', 'congnghe3t@example.com', 'Hà Nội');

INSERT INTO khach_hang (id, ho_ten, so_dien_thoai, email, dia_chi) VALUES
    (1, 'Nguyễn Văn An', '0911111111', 'an@example.com', 'Hà Nội'),
    (2, 'Trần Thị Bình', '0922222222', 'binh@example.com', 'Hà Nội'),
    (3, 'Lê Minh Châu', '0933333333', 'chau@example.com', 'Bắc Ninh');

-- Mật khẩu của cả 4 tài khoản mẫu là Demo3T@2026.
INSERT INTO tai_khoan (ten_dang_nhap, mat_khau_hash, vai_tro, khach_hang_id) VALUES
    ('admin3t', '12345', 'admin', NULL),
    ('nhanvien3t', '12345', 'nhan_vien', NULL),
    ('an3t', '12345', 'khach_hang', 1),
    ('binh3t', '12345', 'khach_hang', 2);

INSERT INTO san_pham(id, ma_san_pham, ten_san_pham, danh_muc_id, nha_cung_cap_id, thuong_hieu, mo_ta, thong_so_ky_thuat, gia, so_luong, anh_dai_dien)
VALUES
    (1, 'SP001', 'Camera Wi-Fi trong nhà', 1, 1, '3T Smart', 'Quan sát từ xa qua điện thoại', 'Độ phân giải 2K; Wi-Fi 2.4 GHz', 690000, 25, 'images/products/camera_wifi.jpg'),
    (2, 'SP002', 'Camera ngoài trời chống nước', 1, 1, '3T Smart', 'Camera giám sát sân vườn', 'IP66; hồng ngoại ban đêm', 1290000, 18, 'images/products/camera_ngoai_troi.jpg'),
    (3, 'SP003', 'Bóng đèn LED Wi-Fi', 2, 2, '3T Smart', 'Đổi màu và hẹn giờ bật tắt', '9W; RGB; Wi-Fi 2.4 GHz', 199000, 60, 'images/products/den_led_wifi.jpg'),
    (4, 'SP004', 'Đèn bàn thông minh', 2, 2, '3T Smart', 'Điều chỉnh độ sáng và nhiệt độ màu', '12W; 3 chế độ sáng', 450000, 30, 'images/products/den_ban.jpg'),
    (5, 'SP005', 'Ổ cắm Wi-Fi thông minh', 3, 2, '3T Smart', 'Bật tắt thiết bị từ xa', '220V; 10A', 249000, 50, 'images/products/o_cam_wifi.jpg'),
    (6, 'SP006', 'Ổ cắm đo điện năng', 3, 2, '3T Smart', 'Theo dõi điện năng tiêu thụ', '220V; 16A', 349000, 35, 'images/products/o_cam_do_dien.jpg'),
    (7, 'SP007', 'Khóa cửa vân tay', 4, 3, '3T Smart', 'Mở khóa bằng vân tay và mật mã', 'Vân tay; mã PIN; chìa cơ', 2990000, 12, 'images/products/khoa_van_tay.jpg'),
    (8, 'SP008', 'Khóa cửa thông minh Wi-Fi', 4, 3, '3T Smart', 'Quản lý khóa từ điện thoại', 'Wi-Fi; mã PIN; thẻ từ', 3590000, 10, 'images/products/khoa_wifi.jpg'),
    (9, 'SP009', 'Cảm biến chuyển động', 5, 1, '3T Smart', 'Phát hiện chuyển động trong phòng', 'Góc quét 120 độ', 399000, 40, 'images/products/cam_bien_chuyen_dong.jpg'),
    (10, 'SP010', 'Cảm biến cửa', 5, 1, '3T Smart', 'Thông báo khi cửa mở', 'Pin; kết nối không dây', 299000, 45, 'images/products/cam_bien_cua.jpg'),
    (11, 'SP011', 'Loa điều khiển giọng nói', 6, 3, '3T Smart', 'Loa thông minh dùng trong gia đình', 'Bluetooth; Wi-Fi', 1190000, 15, 'images/products/loa_thong_minh.jpg'),
    (12, 'SP012', 'Loa Bluetooth mini', 6, 3, '3T Smart', 'Loa nhỏ gọn dễ sử dụng', 'Bluetooth 5.0; pin sạc', 490000, 22, 'images/products/loa_mini.jpg'),
    (13, 'SP013', 'Apple iPhone 15', 7, 3, 'Apple', 'Điện thoại thông minh iOS', 'Màn hình 6.1 inch; kết nối 5G', 16590000, 12, 'images/products/iphone_15.jpg'),
    (14, 'SP014', 'Samsung Galaxy A55 5G', 7, 3, 'Samsung', 'Điện thoại thông minh Android', 'Kết nối 5G; màn hình AMOLED', 8290000, 16, 'images/products/samsung_a55.jpg'),
    (15, 'SP015', 'Xiaomi Redmi Note 13', 7, 3, 'Xiaomi', 'Điện thoại thông minh Android', 'Màn hình AMOLED; sạc nhanh', 4990000, 20, 'images/products/redmi_note_13.jpg'),
    (16, 'SP016', 'Lenovo IdeaPad Slim 3', 8, 3, 'Lenovo', 'Laptop phục vụ học tập và văn phòng', 'RAM 8GB; SSD 512GB (cấu hình minh họa)', 12990000, 12, 'images/products/lenovo_ideapad_slim3.jpg'),
    (17, 'SP017', 'ASUS Vivobook 15', 8, 3, 'ASUS', 'Laptop học tập và làm việc', 'Màn hình 15.6 inch; SSD (cấu hình minh họa)', 13990000, 10, 'images/products/asus_vivobook_15.jpg'),
    (18, 'SP018', 'Dell Inspiron 15', 8, 3, 'Dell', 'Laptop văn phòng', 'Màn hình 15.6 inch; RAM 8GB (cấu hình minh họa)', 15990000, 8, 'images/products/dell_inspiron_15.jpg'),
    (19, 'SP019', 'PC văn phòng Core i5', 9, 3, '3T PC', 'Máy tính để bàn dành cho văn phòng', 'CPU Core i5; RAM 16GB; SSD 512GB (mẫu)', 11990000, 9, 'images/products/pc_van_phong.jpg'),
    (20, 'SP020', 'PC Gaming Ryzen 5', 9, 3, '3T PC', 'Máy tính để bàn phục vụ giải trí', 'CPU Ryzen 5; RAM 16GB; SSD 1TB (mẫu)', 18990000, 6, 'images/products/pc_gaming.jpg'),
    (21, 'SP021', 'Apple iPad thế hệ 10', 10, 3, 'Apple', 'Máy tính bảng học tập và giải trí', 'Màn hình 10.9 inch; Wi-Fi', 10990000, 10, 'images/products/ipad_gen10.jpg'),
    (22, 'SP022', 'Samsung Galaxy Tab A9', 10, 3, 'Samsung', 'Máy tính bảng Android', 'Màn hình 8.7 inch; Wi-Fi', 4690000, 14, 'images/products/galaxy_tab_a9.jpg'),
    (23, 'SP023', 'Apple Watch SE', 11, 3, 'Apple', 'Đồng hồ thông minh kết nối iPhone', 'Theo dõi hoạt động; thông báo', 6990000, 11, 'images/products/apple_watch_se.jpg'),
    (24, 'SP024', 'Samsung Galaxy Watch7', 11, 3, 'Samsung', 'Đồng hồ thông minh kết nối điện thoại', 'Theo dõi vận động; Bluetooth', 7490000, 9, 'images/products/galaxy_watch7.jpg'),
    (25, 'SP025', 'Samsung Smart TV 43 inch', 12, 3, 'Samsung', 'Tivi thông minh kết nối Internet', 'Màn hình 43 inch; ứng dụng xem phim (mẫu)', 7990000, 8, 'images/products/smart_tv_samsung_43.jpg'),
    (26, 'SP026', 'LG Smart TV 55 inch', 12, 3, 'LG', 'Tivi thông minh giải trí gia đình', 'Màn hình 55 inch; Wi-Fi (mẫu)', 12990000, 5, 'images/products/smart_tv_lg_55.jpg'),
    (27, 'SP027', 'TP-Link Router Wi-Fi 6', 13, 1, 'TP-Link', 'Bộ định tuyến mạng không dây', 'Chuẩn Wi-Fi 6; nhiều thiết bị kết nối', 1390000, 22, 'images/products/router_wifi6.jpg'),
    (28, 'SP028', 'TP-Link Wi-Fi Mesh 2 cục', 13, 1, 'TP-Link', 'Bộ phủ sóng Wi-Fi cho gia đình', 'Bộ 2 thiết bị Mesh; Wi-Fi', 2290000, 13, 'images/products/wifi_mesh.jpg'),
    (29, 'SP029', 'Chuột không dây Logitech', 14, 1, 'Logitech', 'Chuột dùng cho laptop và PC', 'Kết nối không dây; pin rời', 350000, 30, 'images/products/chuot_logitech.jpg'),
    (30, 'SP030', 'Bàn phím Bluetooth Logitech', 14, 1, 'Logitech', 'Bàn phím không dây cho máy tính', 'Bluetooth; layout phổ thông', 650000, 0, 'images/products/ban_phim_logitech.jpg');

INSERT INTO anh_san_pham (san_pham_id, duong_dan, mo_ta)
SELECT id, anh_dai_dien, 'Ảnh đại diện sản phẩm'
FROM san_pham;

INSERT INTO don_hang (id, khach_hang_id, tong_tien, trang_thai, dia_chi_giao, ghi_chu) VALUES
    (1, 1, 889000, 'hoan_thanh', 'Hà Nội', 'DON_MAU_3T_001'),
    (2, 2, 598000, 'cho_xac_nhan', 'Hà Nội', 'DON_MAU_3T_002');

INSERT INTO chi_tiet_don_hang (don_hang_id, san_pham_id, so_luong, don_gia) VALUES
    (1, 1, 1, 690000),
    (1, 3, 1, 199000),
    (2, 10, 2, 299000);

INSERT INTO phieu_nhap (san_pham_id, nha_cung_cap_id, so_luong_nhap, gia_nhap, ghi_chu) VALUES
    (1, 1, 25, 480000, 'Nhập kho mẫu'),
    (3, 2, 60, 125000, 'Nhập kho mẫu'),
    (7, 3, 12, 2100000, 'Nhập kho mẫu');

COMMIT;
