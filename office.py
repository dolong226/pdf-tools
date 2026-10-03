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
    import pythoncom
    import win32com.client

    pythoncom.CoInitialize()
    word = None
    try:
        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        word.DisplayAlerts = 0
        doc = word.Documents.Open(str(src), ReadOnly=True, AddToRecentFiles=False)
        try:
            doc.ExportAsFixedFormat(str(dst), 17)  # 17 = wdExportFormatPDF
        finally:
            doc.Close(False)
    finally:
        if word is not None:
            word.Quit()
        pythoncom.CoUninitialize()


def _soffice_to_pdf(soffice, src, dst):
    subprocess.run(
        [soffice, "--headless", "--convert-to", "pdf", "--outdir", str(dst.parent), str(src)],
        check=True, capture_output=True, timeout=300,
    )
    src.with_suffix(".pdf").rename(dst)


WORD_EXTS = {".doc", ".docx", ".rtf", ".odt"}


def office_to_pdf(data, stem, ext):
    ext = ext.lower()
    if ext not in WORD_EXTS:
        raise PdfError("Chỉ hỗ trợ file Word: .docx, .doc, .rtf, .odt")
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = Path(tmp, "in" + ext), Path(tmp, "out.pdf")
        src.write_bytes(data)
        if sys.platform == "win32":
            try:
                _word_to_pdf(src, dst)
            except Exception:
                pass  # không có Word hoặc Word lỗi, thử LibreOffice
        if not dst.exists():
            soffice = _find_soffice()
            if not soffice:
                raise PdfError("Cần cài Microsoft Word hoặc LibreOffice để chuyển Word sang PDF.")
            try:
                _soffice_to_pdf(soffice, src, dst)
            except Exception:
                raise PdfError("Không chuyển được file này sang PDF.")
        return Result(f"{stem}.pdf", dst.read_bytes())
