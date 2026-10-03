"""Chuyển file Office sang PDF bằng Microsoft Office (Windows) hoặc LibreOffice."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from pdf_ops import PdfError, Result


def _find_soffice():
    found = shutil.which("soffice")
    if found:
        return found
    for base in (r"C:\Program Files\LibreOffice", r"C:\Program Files (x86)\LibreOffice"):
        exe = Path(base, "program", "soffice.exe")
        if exe.exists():
            return str(exe)
    return None


def _word_to_pdf(src, dst):
    import win32com.client

    word = win32com.client.DispatchEx("Word.Application")
    try:
        word.Visible = False
        word.DisplayAlerts = 0
        doc = word.Documents.Open(str(src), ReadOnly=True, AddToRecentFiles=False)
        try:
            doc.ExportAsFixedFormat(str(dst), 17)  # 17 = wdExportFormatPDF
        finally:
            doc.Close(False)
    finally:
        word.Quit()


def _powerpoint_to_pdf(src, dst):
    import win32com.client

    # PowerPoint chỉ có một tiến trình dùng chung, nên không được ẩn hay tắt nó
    # khi người dùng đang mở bài thuyết trình khác
    ppt = win32com.client.Dispatch("PowerPoint.Application")
    try:
        deck = ppt.Presentations.Open(str(src), ReadOnly=True, Untitled=False, WithWindow=False)
        try:
            deck.SaveAs(str(dst), 32)  # 32 = ppSaveAsPDF
        finally:
            deck.Close()
    finally:
        if ppt.Presentations.Count == 0:
            ppt.Quit()


def _excel_to_pdf(src, dst):
    import win32com.client

    excel = win32com.client.DispatchEx("Excel.Application")
    try:
        excel.Visible = False
        excel.DisplayAlerts = False
        book = excel.Workbooks.Open(str(src), ReadOnly=True)
        try:
            book.ExportAsFixedFormat(0, str(dst))  # 0 = xlTypePDF, xuất mọi sheet
        finally:
            book.Close(False)
    finally:
        excel.Quit()


def _soffice_to_pdf(soffice, src, dst):
    subprocess.run(
        [soffice, "--headless", "--convert-to", "pdf", "--outdir", str(dst.parent), str(src)],
        check=True, capture_output=True, timeout=300,
    )
    src.with_suffix(".pdf").rename(dst)


# đuôi file -> hàm chuyển bằng Microsoft Office
CONVERTERS = {
    **dict.fromkeys((".doc", ".docx", ".rtf", ".odt"), _word_to_pdf),
    **dict.fromkeys((".ppt", ".pptx", ".pps", ".ppsx", ".odp"), _powerpoint_to_pdf),
    **dict.fromkeys((".xls", ".xlsx", ".xlsm", ".ods"), _excel_to_pdf),
}


def _office_app_to_pdf(convert, src, dst):
    import pythoncom

    pythoncom.CoInitialize()
    try:
        convert(src, dst)
    finally:
        pythoncom.CoUninitialize()


def office_to_pdf(data, stem, ext):
    ext = ext.lower()
    if ext not in CONVERTERS:
        raise PdfError("Chỉ hỗ trợ file Word, PowerPoint và Excel.")
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = Path(tmp, "in" + ext), Path(tmp, "out.pdf")
        src.write_bytes(data)
        if sys.platform == "win32":
            try:
                _office_app_to_pdf(CONVERTERS[ext], src, dst)
            except Exception:
                pass  # không có Microsoft Office hoặc nó báo lỗi, thử LibreOffice
        if not dst.exists():
            soffice = _find_soffice()
            if not soffice:
                raise PdfError("Cần cài Microsoft Office hoặc LibreOffice để chuyển file này sang PDF.")
            try:
                _soffice_to_pdf(soffice, src, dst)
            except Exception:
                raise PdfError("Không chuyển được file này sang PDF.")
        return Result(f"{stem}.pdf", dst.read_bytes())
