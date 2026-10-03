"""Chèn thêm nội dung lên trang PDF: số trang, watermark, ảnh."""
from pathlib import Path

import pymupdf as fitz

from pdf_ops import PdfError, Result, open_pdf, parse_pages

# font có đủ dấu tiếng Việt; 14 font chuẩn của PDF thì không
FONT_PATHS = (
    r"C:\Windows\Fonts\arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
)
MARGIN = 36  # 0,5 inch


def _font():
    for path in FONT_PATHS:
        if Path(path).exists():
            return fitz.Font(fontfile=path)
    return fitz.Font("helv")


def _upright(page):
    """Đưa trang về góc xoay 0 mà không đổi hình hiển thị, để toạ độ chèn khớp với cái người dùng thấy."""
    if page.rotation:
        page.remove_rotation()
    # cô lập nội dung cũ, nếu không phép biến đổi còn dang dở của nó sẽ kéo lệch phần chèn thêm
    page.wrap_contents()
    return page


def _split_position(position):
    try:
        vertical, horizontal = position.split("-")
    except ValueError:
        vertical = horizontal = ""
    if vertical not in ("top", "middle", "bottom") or horizontal not in ("left", "center", "right"):
        raise PdfError("Vị trí không hợp lệ.")
    return vertical, horizontal


def _align(horizontal, page_width, width):
    if horizontal == "left":
        return MARGIN
    if horizontal == "right":
        return page_width - MARGIN - width
    return (page_width - width) / 2


NUMBER_FORMATS = {
    "n": "{n}",
    "n-total": "{n} / {total}",
    "page": "Trang {n}",
    "page-total": "Trang {n} / {total}",
}


def page_numbers(data, stem, position="bottom-center", fmt="n", start=1, size=11, pages=""):
    if fmt not in NUMBER_FORMATS:
        raise PdfError("Kiểu số trang không hợp lệ.")
    vertical, horizontal = _split_position(position)
    if vertical == "middle":
        raise PdfError("Vị trí không hợp lệ.")
    start, size = int(start), max(6, min(float(size), 48))
    doc = open_pdf(data)
    font = _font()
    total = doc.page_count + start - 1
    for i in parse_pages(pages, doc.page_count, default_all=True):
        page = _upright(doc[i])
        text = NUMBER_FORMATS[fmt].format(n=i + start, total=total)
        x = _align(horizontal, page.rect.width, font.text_length(text, size))
        y = MARGIN if vertical == "top" else page.rect.height - MARGIN + size * 0.7
        writer = fitz.TextWriter(page.rect)
        writer.append((x, y), text, font=font, fontsize=size)
        writer.write_text(page)
    return Result(f"{stem}_so-trang.pdf", doc.tobytes(garbage=3, deflate=True))
