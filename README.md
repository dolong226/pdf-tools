# PDF Tools

Bộ công cụ PDF chạy ngay trên máy, giao diện mở bằng trình duyệt. File không bị gửi lên mạng.

- **Sắp xếp**: gộp, tách / trích trang, xoá trang, xoay trang, nén
- **Chuyển đổi**: PDF ↔ ảnh, PDF ↔ Word, PDF → văn bản
- **Bảo mật**: đặt và gỡ mật khẩu

## Chạy

Bấm đúp `run.bat`. Lần đầu sẽ tự cài thư viện (cần Python 3.10 đến 3.13), sau đó trình duyệt mở `http://localhost:8765`.

Word → PDF cần máy có Microsoft Word hoặc LibreOffice.

## Cho máy khác trong cùng mạng dùng chung

```
run.bat --host 0.0.0.0
```

Người khác mở `http://<IP máy bạn>:8765`. Không có đăng nhập, nên chỉ bật trong mạng bạn tin tưởng.
