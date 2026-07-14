# PHẦN 1: THIẾT KẾ KIẾN TRÚC

## 7.1. Phân tích nhu cầu

- **Khách hàng đang gặp vấn đề gì?**
  Khách hàng (trung tâm đào tạo) hiện đang dùng Google Form và Excel để quản lý đăng ký Workshop, dẫn đến các vấn đề nghiêm trọng như:
  - Dữ liệu bị rác (sinh viên đăng ký trùng).
  - Khó kiểm soát số lượng (workshop đủ người/đóng đăng ký nhưng vẫn nhận thêm).
  - Khó tra cứu (không xem được danh sách sinh viên theo workshop hoặc workshop theo sinh viên).
  - Tốn công sức quản lý thủ công (phải tổng hợp bằng tay từ Excel).

- **Người dùng chính của hệ thống là ai?**
  - Sinh viên: Là người đăng ký tham gia workshop, xem danh sách workshop mình đã đăng ký.
  - Quản trị viên (Nhân viên trung tâm): Tạo, quản lý các workshop, xem danh sách tham gia để cấp chứng nhận hoặc chuẩn bị hội trường.

- **Hệ thống cần giải quyết những chức năng nào?**
  - Quản lý Sinh viên (Tạo, Xem danh sách).
  - Quản lý Workshop (Tạo, Xem danh sách, Xem chi tiết trạng thái).
  - Quản lý Đăng ký (Đăng ký, Hủy đăng ký).
  - Tra cứu chéo (Xem sinh viên của workshop, Xem workshop của sinh viên).
  - Ràng buộc logic quan trọng: chặn đăng ký trùng, chặn workshop đóng, chặn workshop đủ người, chặn sinh viên/workshop không tồn tại.

- **Chức năng quan trọng nhất là gì?**
  Chức năng **Đăng ký workshop (`POST /registrations`)** là cốt lõi nhất. Chức năng này phải chịu trách nhiệm xử lý các logic ràng buộc (sức chứa, trạng thái đóng mở, chống trùng lặp) để đảm bảo tính đúng đắn của dữ liệu.

## 7.2. Thiết kế cơ sở dữ liệu

**Các quyết định thiết kế**:
- **Workshop status**: `OPEN` (Đang mở đăng ký), `CLOSED` (Đã đóng đăng ký), `FULL` (Đã đủ người), `CANCELLED` (Đã hủy).
- **Student status**: `ACTIVE` (Đang học), `INACTIVE` (Đã nghỉ/ra trường). Chỉ cho phép `ACTIVE` đăng ký.
- **Registration status**: `REGISTERED` (Đăng ký thành công), `CANCELLED` (Sinh viên hủy đăng ký). Khi sinh viên hủy đăng ký, chỉ cập nhật trạng thái chứ KHÔNG xóa record, để lưu vết lịch sử (soft delete).
- **Tính duy nhất**: `email` hoặc `student_code` phải là duy nhất (UNIQUE) để định danh sinh viên.
- **Dữ liệu trả về**: Trả về dữ liệu lồng nhau (Nested) trong các API lấy chi tiết để dễ dàng hiển thị bên Frontend, hạn chế Frontend phải gọi nhiều API liên tục.
- **Cập nhật trạng thái Workshop**: Khi số lượng đăng ký đạt `maximum_participants`, tự động chuyển trạng thái của Workshop thành `FULL`.

**Cấu trúc các bảng (Table Schema)**:

### 1. Bảng `Student` (Sinh viên)
| Trường (Field) | Kiểu dữ liệu | Vai trò | Chú thích |
| --- | --- | --- | --- |
| `id` | INT | Khóa chính (PK) | Tự động tăng |
| `student_code` | VARCHAR | Khóa Unique | Mã số sinh viên, không trùng lặp |
| `full_name` | VARCHAR | Dữ liệu | Tên đầy đủ |
| `email` | VARCHAR | Khóa Unique | Email sinh viên |
| `status` | VARCHAR | Dữ liệu | `ACTIVE` hoặc `INACTIVE` |

### 2. Bảng `Workshop` (Sự kiện)
| Trường (Field) | Kiểu dữ liệu | Vai trò | Chú thích |
| --- | --- | --- | --- |
| `id` | INT | Khóa chính (PK) | Tự động tăng |
| `title` | VARCHAR | Dữ liệu | Tên workshop |
| `description` | TEXT | Dữ liệu | Mô tả chi tiết |
| `maximum_participants` | INT | Dữ liệu | Giới hạn số người tham gia |
| `start_time` | DATETIME | Dữ liệu | Thời gian bắt đầu |
| `status` | VARCHAR | Dữ liệu | `OPEN`, `CLOSED`, `FULL`, `CANCELLED` |

### 3. Bảng `Registration` (Bảng trung gian quản lý đăng ký)
| Trường (Field) | Kiểu dữ liệu | Vai trò | Chú thích |
| --- | --- | --- | --- |
| `id` | INT | Khóa chính (PK) | Tự động tăng |
| `student_id` | INT | Khóa ngoại (FK) | Tham chiếu `Student.id` |
| `workshop_id` | INT | Khóa ngoại (FK) | Tham chiếu `Workshop.id` |
| `registered_at` | DATETIME | Dữ liệu | Thời gian ấn nút đăng ký |
| `status` | VARCHAR | Dữ liệu | `REGISTERED` hoặc `CANCELLED` |

**Loại quan hệ**:
- Bảng `Student` và `Registration` có quan hệ **1 - N** (1 Sinh viên có nhiều Đăng ký).
- Bảng `Workshop` và `Registration` có quan hệ **1 - N** (1 Workshop có nhiều Đăng ký).
- => Bảng `Student` và `Workshop` có quan hệ **N - N** thông qua bảng trung gian `Registration`.
