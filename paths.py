"""Vị trí file của app, đúng cả khi chạy từ mã nguồn lẫn khi đã đóng gói thành .exe."""
import sys
from pathlib import Path

FROZEN = getattr(sys, "frozen", False)

# file đi kèm chỉ đọc (giao diện); PyInstaller giải nén chúng vào thư mục tạm _MEIPASS
RESOURCE_DIR = Path(sys._MEIPASS) if FROZEN else Path(__file__).parent

# dữ liệu tải về cần giữ lại giữa các lần chạy; đặt cạnh file .exe
DATA_DIR = Path(sys.executable).parent if FROZEN else Path(__file__).parent
