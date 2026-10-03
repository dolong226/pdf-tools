"""Các thao tác xử lý PDF. Mỗi hàm nhận bytes và trả về một Result."""
import base64
import io
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path

import pymupdf as fitz
from PIL import Image, ImageOps

PDF_MIME = "application/pdf"
ZIP_MIME = "application/zip"
DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


class PdfError(Exception):
    """Lỗi do đầu vào của người dùng, hiển thị nguyên văn lên giao diện."""


@dataclass
class Result:
    name: str
    data: bytes
    mime: str = PDF_MIME


def open_pdf(data, password=None):
    try:
        doc = fitz.open(stream=data, filetype="pdf")
    except Exception:
        raise PdfError("File không phải PDF hợp lệ hoặc đã bị hỏng.")
    if doc.needs_pass:
        if not password:
            raise PdfError("PDF có mật khẩu. Hãy dùng công cụ \"Gỡ mật khẩu\" trước.")
        if not doc.authenticate(password):
            raise PdfError("Mật khẩu không đúng.")
    return doc


def parse_pages(spec, total, default_all=False):
    """Đổi chuỗi kiểu "1-3, 5, 8-" thành danh sách chỉ số trang (từ 0), giữ nguyên thứ tự."""
    spec = (spec or "").strip()
    if not spec:
        if default_all:
            return list(range(total))
        raise PdfError("Chưa nhập trang. Ví dụ: 1-3, 5, 8-")
    pages = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            if "-" in part:
                a, b = part.split("-", 1)
                start = int(a) if a.strip() else 1
                end = int(b) if b.strip() else total
            else:
                start = end = int(part)
        except ValueError:
            raise PdfError(f"Không hiểu \"{part}\". Ví dụ đúng: 1-3, 5, 8-")
        if not (1 <= start <= total and 1 <= end <= total):
            raise PdfError(f"\"{part}\" nằm ngoài phạm vi, file chỉ có {total} trang.")
        step = 1 if end >= start else -1
        pages.extend(range(start - 1, end - 1 + step, step))
    if not pages:
        raise PdfError("Chưa nhập trang. Ví dụ: 1-3, 5, 8-")
    return pages


def _save(doc):
    return doc.tobytes(garbage=3, deflate=True)


def _zip(items):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, data in items:
            zf.writestr(name, data)
    return buf.getvalue()


def bundle(results, name):
    """Gom kết quả của nhiều file vào một zip. Kết quả vốn là zip thì bung ra thư mục riêng."""
    items = []
    for stem, result in results:
        if result.mime == ZIP_MIME:
            with zipfile.ZipFile(io.BytesIO(result.data)) as zf:
                items += [(f"{stem}/{entry}", zf.read(entry)) for entry in zf.namelist()]
        else:
            items.append((result.name, result.data))
    return Result(name, _zip(items), ZIP_MIME)


def _select(data, pages):
    doc = open_pdf(data)
    doc.select(pages)
    return _save(doc)


def info(data):
    doc = fitz.open(stream=data, filetype="pdf")
    if doc.needs_pass:
        return {"pages": None, "encrypted": True}
    return {"pages": doc.page_count, "encrypted": False}


def thumbnails(data, width=180):
    """Ảnh thu nhỏ của từng trang, dạng data URL để giao diện hiển thị trực tiếp."""
    urls = []
    for page in open_pdf(data):
        zoom = width / max(page.rect.width, page.rect.height)
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
        urls.append("data:image/jpeg;base64," + base64.b64encode(pix.tobytes("jpg", jpg_quality=70)).decode())
    return urls


def merge(files, stem):
    if len(files) < 2:
        raise PdfError("Cần ít nhất 2 file để gộp.")
    out = fitz.open()
    for data in files:
        out.insert_pdf(open_pdf(data))
    return Result(f"{stem}_gop.pdf", _save(out))


def split(data, stem, mode="ranges", pages="", every=1):
    total = open_pdf(data).page_count
    if mode == "each":
        groups = [[i] for i in range(total)]
    elif mode == "every":
        every = int(every or 0)
        if every < 1:
            raise PdfError("Số trang mỗi file phải từ 1 trở lên.")
        groups = [list(range(i, min(i + every, total))) for i in range(0, total, every)]
    else:
        groups = [parse_pages(g, total) for g in pages.split(";") if g.strip()]
        if not groups:
            raise PdfError("Chưa nhập trang. Ví dụ: 1-3, 5, 8-")
    if len(groups) == 1:
        return Result(f"{stem}_trich.pdf", _select(data, groups[0]))
    width = len(str(len(groups)))
    items = [(f"{stem}_{str(i).zfill(width)}.pdf", _select(data, g)) for i, g in enumerate(groups, 1)]
    return Result(f"{stem}_tach.zip", _zip(items), ZIP_MIME)


def delete_pages(data, stem, pages=""):
    doc = open_pdf(data)
    remove = set(parse_pages(pages, doc.page_count))
    keep = [i for i in range(doc.page_count) if i not in remove]
    if not keep:
        raise PdfError("Không thể xoá toàn bộ trang.")
    doc.select(keep)
    return Result(f"{stem}_da-xoa.pdf", _save(doc))


def organize(data, stem, pages=None):
    """Sắp lại file theo danh sách [{"page": số trang gốc, "rotate": góc xoay thêm}, ...]."""
    doc = open_pdf(data)
    try:
        layout = [(int(item["page"]), int(item.get("rotate", 0))) for item in pages or []]
    except (AttributeError, KeyError, TypeError, ValueError):
        raise PdfError("Danh sách trang không hợp lệ.")
    if not layout:
        raise PdfError("Phải giữ lại ít nhất một trang.")
    if any(not 1 <= page <= doc.page_count or rotate % 90 for page, rotate in layout):
        raise PdfError("Danh sách trang không hợp lệ.")
    rotations = [page.rotation for page in doc]
    doc.select([page - 1 for page, _ in layout])
    for i, (page, rotate) in enumerate(layout):
        doc[i].set_rotation((rotations[page - 1] + rotate) % 360)
    return Result(f"{stem}_sap-xep.pdf", _save(doc))


def rotate(data, stem, angle=90, pages=""):
    angle = int(angle)
    if angle % 90:
        raise PdfError("Góc xoay phải là bội số của 90.")
    doc = open_pdf(data)
    for i in parse_pages(pages, doc.page_count, default_all=True):
        page = doc[i]
        page.set_rotation((page.rotation + angle) % 360)
    return Result(f"{stem}_xoay.pdf", _save(doc))


# mức nén -> (ngưỡng dpi, dpi đích, chất lượng JPEG); None = không đụng tới ảnh
COMPRESS_LEVELS = {"light": None, "medium": (180, 150, 75), "strong": (110, 96, 55)}


def compress(data, stem, level="medium"):
    if level not in COMPRESS_LEVELS:
        raise PdfError("Mức nén không hợp lệ.")
    doc = open_pdf(data)
    images = COMPRESS_LEVELS[level]
    if images and hasattr(doc, "rewrite_images"):
        threshold, target, quality = images
        doc.rewrite_images(dpi_threshold=threshold, dpi_target=target, quality=quality)
    out = doc.tobytes(garbage=4, deflate=True, use_objstms=1)
    if len(out) >= len(data):
        out = data  # file đã tối ưu sẵn, trả lại bản gốc
    return Result(f"{stem}_nen.pdf", out)


def to_images(data, stem, fmt="png", dpi=150, pages=""):
    fmt = "jpg" if fmt in ("jpg", "jpeg") else "png"
    dpi = max(36, min(int(dpi), 600))
    doc = open_pdf(data)
    selected = parse_pages(pages, doc.page_count, default_all=True)
    width = len(str(doc.page_count))
    items = []
    for i in selected:
        pix = doc[i].get_pixmap(dpi=dpi, alpha=False)
        img = pix.tobytes("jpg", jpg_quality=90) if fmt == "jpg" else pix.tobytes("png")
        items.append((f"{stem}_trang-{str(i + 1).zfill(width)}.{fmt}", img))
    if len(items) == 1:
        name, img = items[0]
        return Result(name, img, "image/jpeg" if fmt == "jpg" else "image/png")
    return Result(f"{stem}_anh.zip", _zip(items), ZIP_MIME)


A4 = (595, 842)


def prepare_image(data):
    """Trả về (bytes, rộng, cao) ở định dạng PDF nhúng được, đã xoay đúng theo EXIF."""
    try:
        im = Image.open(io.BytesIO(data))
        im.load()
    except Exception:
        raise PdfError("Có file không phải ảnh hợp lệ.")
    upright = im.getexif().get(0x0112, 1) == 1
    if im.format in ("JPEG", "PNG") and upright and im.mode in ("RGB", "L", "RGBA", "P"):
        return data, im.width, im.height
    im = ImageOps.exif_transpose(im)
    buf = io.BytesIO()
    if im.mode in ("RGBA", "LA", "P"):
        im.convert("RGBA").save(buf, "PNG")
    else:
        im.convert("RGB").save(buf, "JPEG", quality=90)
    return buf.getvalue(), im.width, im.height


def from_images(files, stem, size="a4", margin=0):
    if not files:
        raise PdfError("Chưa chọn ảnh.")
    margin = max(0, min(int(margin or 0), 200))
    out = fitz.open()
    for data in files:
        img, w, h = prepare_image(data)
        if size == "a4":
            pw, ph = A4 if h >= w else A4[::-1]
        else:
            pw, ph = w * 0.75 + 2 * margin, h * 0.75 + 2 * margin  # 96 dpi -> point
        page = out.new_page(width=pw, height=ph)
        page.insert_image(fitz.Rect(margin, margin, pw - margin, ph - margin), stream=img)
    return Result(f"{stem}.pdf", _save(out))


def text_result(parts, stem):
    parts = [text.strip() for text in parts]
    if not any(parts):
        raise PdfError("Không tìm thấy chữ. Có thể đây là PDF scan (toàn ảnh), hãy bật nhận dạng chữ (OCR).")
    text = "\n\n".join(f"--- Trang {i} ---\n{t}" for i, t in enumerate(parts, 1))
    return Result(f"{stem}.txt", text.encode("utf-8"), "text/plain; charset=utf-8")


def to_text(data, stem):
    return text_result([page.get_text() for page in open_pdf(data)], stem)


def to_docx(data, stem):
    from pdf2docx import Converter

    open_pdf(data)  # báo lỗi sớm nếu file hỏng hoặc có mật khẩu
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = Path(tmp, "in.pdf"), Path(tmp, "out.docx")
        src.write_bytes(data)
        cv = Converter(str(src))
        try:
            cv.convert(str(dst))
        finally:
            cv.close()
        return Result(f"{stem}.docx", dst.read_bytes(), DOCX_MIME)


def lock(data, stem, password=""):
    if not password:
        raise PdfError("Chưa nhập mật khẩu.")
    doc = open_pdf(data)
    out = doc.tobytes(encryption=fitz.PDF_ENCRYPT_AES_256, user_pw=password, owner_pw=password,
                      garbage=3, deflate=True)
    return Result(f"{stem}_khoa.pdf", out)


def unlock(data, stem, password=""):
    doc = open_pdf(data, password=password)
    out = doc.tobytes(encryption=fitz.PDF_ENCRYPT_NONE, garbage=3, deflate=True)
    return Result(f"{stem}_mo-khoa.pdf", out)
