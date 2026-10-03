"""Chèn thêm nội dung lên trang PDF: số trang, watermark, ảnh."""
from pathlib import Path

import pymupdf as fitz

from pdf_ops import PdfError, Result, open_pdf, parse_pages, prepare_image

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
    doc.subset_fonts()  # chỉ nhúng các ký tự đã dùng, không thì file nặng thêm cả font
    return Result(f"{stem}_so-trang.pdf", doc.tobytes(garbage=3, deflate=True))


COLORS = {"gray": (0.5, 0.5, 0.5), "red": (0.85, 0.1, 0.1), "blue": (0.1, 0.3, 0.8), "black": (0, 0, 0)}


def watermark(data, stem, text="", opacity=20, angle=45, color="gray", pages=""):
    text = text.strip()
    if not text:
        raise PdfError("Chưa nhập nội dung watermark.")
    if color not in COLORS:
        raise PdfError("Màu không hợp lệ.")
    opacity = max(5, min(int(opacity), 100)) / 100
    angle = int(angle)
    doc = open_pdf(data)
    font = _font()
    unit = font.text_length(text, 1)
    for i in parse_pages(pages, doc.page_count, default_all=True):
        page = _upright(doc[i])
        rect = page.rect
        # chữ chéo 45° dài tối đa cỡ 1,41 lần cạnh ngắn; chừa lề nên chỉ dùng khoảng 80%
        span = min(rect.width, rect.height) * 1.13 if angle else rect.width * 0.7
        size = min(span / unit, 120)
        center = fitz.Point(rect.width / 2, rect.height / 2)
        start = (center.x - unit * size / 2, center.y + size * 0.35)
        writer = fitz.TextWriter(rect, opacity=opacity, color=COLORS[color])
        writer.append(start, text, font=font, fontsize=size)
        writer.write_text(page, morph=(center, fitz.Matrix(angle)))
    doc.subset_fonts()  # chỉ nhúng các ký tự đã dùng, không thì file nặng thêm cả font
    return Result(f"{stem}_watermark.pdf", doc.tobytes(garbage=3, deflate=True))


def stamp_image(data, stem, image=None, position="bottom-right", width=25, pages=""):
    if not image:
        raise PdfError("Chưa chọn ảnh để chèn.")
    vertical, horizontal = _split_position(position)
    width = max(5, min(float(width), 100)) / 100
    img, w, h = prepare_image(image)
    doc = open_pdf(data)
    # không chọn trang thì chèn vào trang cuối, nơi thường đặt chữ ký
    selected = parse_pages(pages, doc.page_count) if pages.strip() else [doc.page_count - 1]
    xref = 0
    for i in selected:
        page = _upright(doc[i])
        rect = page.rect
        iw = min(rect.width * width, rect.width - 2 * MARGIN)
        ih = iw * h / w
        x = _align(horizontal, rect.width, iw)
        y = {"top": MARGIN, "middle": (rect.height - ih) / 2, "bottom": rect.height - MARGIN - ih}[vertical]
        target = fitz.Rect(x, y, x + iw, y + ih)
        if xref:
            page.insert_image(target, xref=xref)  # dùng lại ảnh đã nhúng, file không phình theo số trang
        else:
            xref = page.insert_image(target, stream=img)
    return Result(f"{stem}_chen-anh.pdf", doc.tobytes(garbage=3, deflate=True))
