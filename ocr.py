"""Nhận dạng chữ (OCR) cho PDF scan, dùng Tesseract tích hợp sẵn trong PyMuPDF."""
import io
import threading
import urllib.request
from pathlib import Path

import pymupdf as fitz

import pdf_ops
from pdf_ops import PdfError, Result, open_pdf
from stamp import _font, _upright

TESSDATA_DIR = Path(__file__).parent / "tessdata"
TESSDATA_URL = "https://github.com/tesseract-ocr/tessdata_fast/raw/main/{lang}.traineddata"
LANGUAGES = ("vie", "eng")
DPI = {"standard": 200, "high": 300}

_download_lock = threading.Lock()


def _ensure_tessdata(languages):
    """Tải dữ liệu ngôn ngữ còn thiếu (vài MB mỗi ngôn ngữ, chỉ lần đầu)."""
    with _download_lock:
        for lang in languages:
            target = TESSDATA_DIR / f"{lang}.traineddata"
            if target.exists():
                continue
            TESSDATA_DIR.mkdir(exist_ok=True)
            partial = target.with_suffix(".part")
            try:
                urllib.request.urlretrieve(TESSDATA_URL.format(lang=lang), partial)
                partial.replace(target)
            except OSError:
                partial.unlink(missing_ok=True)
                raise PdfError("Không tải được dữ liệu nhận dạng chữ. Lần đầu dùng OCR cần có mạng.")


def _check(lang, quality):
    languages = lang.split("+")
    if not languages or any(code not in LANGUAGES for code in languages):
        raise PdfError("Ngôn ngữ OCR không hợp lệ.")
    if quality not in DPI:
        raise PdfError("Chất lượng OCR không hợp lệ.")
    _ensure_tessdata(languages)


def _has_text(page):
    return bool(page.get_text().strip())


def _recognise(page, lang, quality):
    """OCR một trang, trả về danh sách dòng; mỗi dòng gồm các từ dạng [x0, y0, x1, y1, chữ]."""
    textpage = page.get_textpage_ocr(language=lang, dpi=DPI[quality], full=True, tessdata=str(TESSDATA_DIR))
    lines = []
    for block in page.get_text("rawdict", textpage=textpage)["blocks"]:
        for line in block.get("lines", []):
            # MuPDF hay làm rơi dấu cách sau chữ có dấu tiếng Việt ("nghỉhọc"), nên tự tách từ
            # theo khoảng hở giữa các ký tự: trong một từ chúng nằm sát nhau
            gap_limit = (line["bbox"][3] - line["bbox"][1]) * 0.15
            words, word = [], None
            for span in line["spans"]:
                for char in span["chars"]:
                    x0, y0, x1, y1 = char["bbox"]
                    if char["c"].isspace():
                        word = None
                    elif word is None or x0 - word[2] > gap_limit:
                        word = [x0, y0, x1, y1, char["c"]]
                        words.append(word)
                    else:
                        word[1:5] = min(word[1], y0), x1, max(word[3], y1), word[4] + char["c"]
            if words:
                lines.append(words)
    return lines


def ocr_pdf(data, stem, lang="vie+eng", quality="standard"):
    """Thêm lớp chữ ẩn lên các trang scan để tìm kiếm và bôi chọn được, giữ nguyên hình trang gốc."""
    _check(lang, quality)
    doc = open_pdf(data)
    font = _font()
    recognised = 0
    for page in doc:
        if _has_text(page):
            continue
        _upright(page)
        lines = _recognise(page, lang, quality)
        writer = fitz.TextWriter(page.rect)
        for x0, y0, x1, y1, word in (word for line in lines for word in line):
            unit = font.text_length(word, 1)
            if not unit:
                continue
            # co chữ cho vừa khít chiều ngang ô nhận dạng được, để vùng bôi chọn trùng với chữ trong ảnh;
            # dấu cách đi kèm để khi trích hay tìm kiếm các từ không bị dính vào nhau
            writer.append((x0, y1 - (y1 - y0) * 0.2), word + " ", font=font, fontsize=(x1 - x0) / unit)
        if lines:
            writer.write_text(page, render_mode=3)  # 3 = chữ ẩn
            recognised += 1
    if not recognised:
        raise PdfError("Không có trang scan nào cần nhận dạng: các trang đều đã có chữ hoặc trống.")
    doc.subset_fonts()
    return Result(f"{stem}_ocr.pdf", doc.tobytes(garbage=3, deflate=True))


def _page_lines(page, lang, quality):
    """Các dòng chữ của một trang: lấy trực tiếp nếu trang có chữ, OCR nếu là trang scan."""
    if _has_text(page):
        return page.get_text().splitlines()
    return [" ".join(word[4] for word in line) for line in _recognise(_upright(page), lang, quality)]


def to_text(data, stem, ocr=False, lang="vie+eng", quality="standard"):
    if not ocr:
        return pdf_ops.to_text(data, stem)
    _check(lang, quality)
    parts = ["\n".join(_page_lines(page, lang, quality)) for page in open_pdf(data)]
    return pdf_ops.text_result(parts, stem)


def to_docx(data, stem, ocr=False, lang="vie+eng", quality="standard"):
    doc = open_pdf(data)
    if not ocr or all(_has_text(page) for page in doc):
        return pdf_ops.to_docx(data, stem)
    # pdf2docx không đọc được trang scan, nên với file scan chỉ xuất phần chữ nhận dạng được
    from docx import Document

    _check(lang, quality)
    out = Document()
    for page in doc:
        if page.number:
            out.add_page_break()
        for line in _page_lines(page, lang, quality):
            out.add_paragraph(line)
    buffer = io.BytesIO()
    out.save(buffer)
    return Result(f"{stem}.docx", buffer.getvalue(), pdf_ops.DOCX_MIME)
