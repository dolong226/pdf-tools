# PDF Tools

Bộ công cụ PDF chạy ngay trên máy, giao diện mở bằng trình duyệt. File không bị gửi lên mạng.

| Nhóm | Công cụ |
| --- | --- |
| Sắp xếp | Gộp, sắp xếp trang (kéo thả, xoay, bỏ trang), tách / trích trang, xoá trang, xoay trang, nén |
| Chuyển đổi | PDF ↔ ảnh, PDF → Word, Word / PowerPoint / Excel → PDF, PDF → văn bản, OCR file scan |
| Chèn thêm | Đánh số trang, watermark, chèn ảnh / chữ ký |
| Bảo mật | Đặt và gỡ mật khẩu |

Các công cụ cần chọn trang đều hiện ảnh thu nhỏ để bấm chọn. Công cụ xử lý một file nhận được nhiều file cùng lúc và trả kết quả trong một file zip.

## Chạy từ mã nguồn

Bấm đúp `run.bat`. Lần đầu sẽ tự cài thư viện (cần Python 3.10 đến 3.13), sau đó trình duyệt mở `http://localhost:8765`.

## Đóng gói thành file .exe

Chạy `build.bat` để tạo `dist\PDFTools.exe` (khoảng 100 MB). File này chạy được trên máy Windows không cài Python: bấm đúp là mở, đóng cửa sổ đen là tắt.

## Phần mềm đi kèm

- **Office → PDF** cần máy có Microsoft Office hoặc LibreOffice.
- **OCR** tự tải dữ liệu nhận dạng tiếng Việt và tiếng Anh (khoảng 5 MB) ở lần dùng đầu tiên, nên lần đó cần có mạng. Dữ liệu lưu trong thư mục `tessdata` cạnh app.

## Cho máy khác trong cùng mạng dùng chung

```
run.bat --host 0.0.0.0
```

Người khác mở `http://<IP máy bạn>:8765`. Không có đăng nhập, nên chỉ bật trong mạng bạn tin tưởng.

## Cấu trúc

| File | Vai trò |
| --- | --- |
| `app.py` | Server FastAPI: nhận file, gọi công cụ, trả kết quả |
| `pdf_ops.py` | Các thao tác PDF cơ bản |
| `stamp.py` | Số trang, watermark, chèn ảnh |
| `ocr.py` | Nhận dạng chữ |
| `office.py` | Chuyển file Office sang PDF |
| `static/` | Giao diện |
