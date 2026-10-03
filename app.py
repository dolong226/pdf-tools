"""Server local cho bộ công cụ PDF. Chạy: python app.py"""
import argparse
import json
import socket
import sys
import threading
import webbrowser
from pathlib import Path
from urllib.parse import quote

import uvicorn
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles

import ocr
import office
import pdf_ops
import stamp
from paths import RESOURCE_DIR
from pdf_ops import PdfError

app = FastAPI(title="PDF Tools")

# tên công cụ -> (hàm xử lý, nhận nhiều file?)
TOOLS = {
    "merge": (pdf_ops.merge, True),
    "organize": (pdf_ops.organize, False),
    "split": (pdf_ops.split, False),
    "delete": (pdf_ops.delete_pages, False),
    "rotate": (pdf_ops.rotate, False),
    "compress": (pdf_ops.compress, False),
    "to-images": (pdf_ops.to_images, False),
    "from-images": (pdf_ops.from_images, True),
    "to-text": (ocr.to_text, False),
    "to-docx": (ocr.to_docx, False),
    "from-office": (office.office_to_pdf, False),
    "ocr": (ocr.ocr_pdf, False),
    "page-numbers": (stamp.page_numbers, False),
    "watermark": (stamp.watermark, False),
    "stamp-image": (stamp.stamp_image, False),
    "lock": (pdf_ops.lock, False),
    "unlock": (pdf_ops.unlock, False),
}


def unique_stems(paths):
    """Tên không đuôi của từng file, thêm (2), (3)... nếu trùng để không ghi đè nhau trong zip."""
    seen, stems = {}, []
    for path in paths:
        count = seen[path.stem] = seen.get(path.stem, 0) + 1
        stems.append(path.stem if count == 1 else f"{path.stem} ({count})")
    return stems


@app.post("/api/info")
def info(file: UploadFile = File(...)):
    try:
        return pdf_ops.info(file.file.read())
    except Exception:
        raise HTTPException(400, "File không phải PDF hợp lệ.")


@app.post("/api/preview")
def preview(file: UploadFile = File(...)):
    try:
        return {"pages": pdf_ops.thumbnails(file.file.read())}
    except PdfError as e:
        raise HTTPException(400, str(e))


@app.post("/api/{tool}")
def run_tool(
    tool: str,
    files: list[UploadFile] = File(...),
    options: str = Form("{}"),
    extra: UploadFile | None = File(None),  # file phụ đi kèm, hiện là ảnh cần chèn
):
    if tool not in TOOLS:
        raise HTTPException(404, "Không có công cụ này.")
    func, multi = TOOLS[tool]
    try:
        opts = json.loads(options)
        if not isinstance(opts, dict):
            raise ValueError
    except ValueError:
        raise HTTPException(400, "Tuỳ chọn không hợp lệ.")

    if extra is not None:
        opts["image"] = extra.file.read()
    paths = [Path(f.filename or "file") for f in files]
    payload = [f.file.read() for f in files]
    batch = not multi and len(files) > 1

    def call(data, path, stem):
        extra = {"ext": path.suffix} if tool == "from-office" else {}
        try:
            return func(data, stem, **opts, **extra)
        except PdfError as e:
            raise HTTPException(400, f"{path.name}: {e}" if batch else str(e))
        except (TypeError, ValueError):
            raise HTTPException(400, "Tuỳ chọn không hợp lệ.")
        except Exception as e:
            raise HTTPException(500, f"Xử lý thất bại: {e}")

    if batch:
        # nhiều file cho công cụ một file: xử lý lần lượt rồi đóng gói chung một zip
        stems = unique_stems(paths)
        results = [(stem, call(data, path, stem)) for data, path, stem in zip(payload, paths, stems)]
        result = pdf_ops.bundle(results, f"{tool}_{len(files)}-file.zip")
    else:
        result = call(payload if multi else payload[0], paths[0], paths[0].stem)

    headers = {"Content-Disposition": f"attachment; filename*=UTF-8''{quote(result.name)}"}
    return Response(result.data, media_type=result.mime, headers=headers)


app.mount("/", StaticFiles(directory=RESOURCE_DIR / "static", html=True), name="static")


def already_running(port):
    with socket.socket() as probe:
        probe.settimeout(0.5)
        return probe.connect_ex(("127.0.0.1", port)) == 0


if __name__ == "__main__":
    # console Windows dùng bảng mã cũ có thể không in được tiếng Việt; đừng để việc đó làm sập app
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description="Bộ công cụ PDF chạy local")
    parser.add_argument("--host", default="127.0.0.1", help="dùng 0.0.0.0 để máy khác trong mạng LAN truy cập được")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    url = f"http://localhost:{args.port}"
    if already_running(args.port):
        # bấm mở lần hai: dùng lại app đang chạy thay vì báo lỗi trùng cổng
        if not args.no_browser:
            webbrowser.open(url)
        sys.exit(f"PDF Tools đang chạy sẵn ở {url}")
    print(f"PDF Tools đang chạy ở {url}\nĐóng cửa sổ này để tắt.\n")
    if not args.no_browser:
        threading.Timer(1.0, webbrowser.open, [url]).start()
    uvicorn.run(app, host=args.host, port=args.port)
