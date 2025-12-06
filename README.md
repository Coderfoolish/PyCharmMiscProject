# 📅 AI Calendar - Ứng dụng Quản lý Lịch trình Thông minh

> Đồ án môn học: Xây dựng ứng dụng quản lý cá nhân với Python
> Giảng viên hướng dẫn: [Tên GVHD]
> Sinh viên thực hiện: [Tên Của Bạn]

## 📖 Giới thiệu

**AI Calendar** là ứng dụng quản lý sự kiện cá nhân chạy trên nền tảng Desktop/Web (Local). Điểm đặc biệt của ứng dụng là khả năng **Xử lý ngôn ngữ tự nhiên (NLP) tiếng Việt**, cho phép người dùng nhập liệu nhanh chóng bằng các câu thoại đời thường thay vì thao tác thủ công.

---

## 🚀 Tính Năng Chính

* **🗣️ Nhập liệu NLP Tiếng Việt:**
    * Hiểu câu lệnh tự nhiên: *"Họp marketing lúc 9h sáng mai tại phòng B"*.
    * Tự động trích xuất: Tên sự kiện, Thời gian, Địa điểm, Nhắc nhở.
    * Tự động sửa lỗi nhập liệu (vd: "mai" -> "ngày mai").
* **🗂️ Quản lý sự kiện (CRUD):**
    * Thêm, Sửa, Xóa sự kiện.
    * Lọc lịch theo Ngày/Tuần/Tháng.
    * Tìm kiếm sự kiện theo từ khóa.
* **💾 Lưu trữ dữ liệu:**
    * Sử dụng **SQLite** để lưu trữ bền vững (không mất dữ liệu khi tắt app).
* **⏰ Hệ thống nhắc nhở:**
    * Cảnh báo (Pop-up) khi sự kiện sắp diễn ra trong vòng 5 phút.
* **📂 Tiện ích mở rộng:**
    * Xuất file lịch chuẩn `.ics` (Google Calendar/Outlook).
    * Xuất file backup `.json`.
* **🎨 Giao diện:**
    * Thiết kế Clean UI (Light Mode) chuyên nghiệp.

---

## 🛠️ Yêu cầu cài đặt

* **Ngôn ngữ:** Python 3.8+
* **Thư viện:** Streamlit, Pandas, Plotly, Dateparser, Ics

### Hướng dẫn cài đặt chi tiết

**Bước 1:** Tải hoặc Clone dự án về máy.

**Bước 2:** Cài đặt các thư viện phụ thuộc bằng lệnh:
```bash
pip install -r requirements.txt
```
Bước 3: Chạy ứng dụng:
```bash
streamlit run app.py
```
## 📂 Cấu Trúc Dự Án
```text
AI-Calendar/
├── app.py              # Source code chính (Giao diện & Logic)
├── events.db           # Database SQLite (Tự động tạo)
├── requirements.txt    # Danh sách thư viện cần thiết
└── README.md           # Tài liệu hướng dẫn
```