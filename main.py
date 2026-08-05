"""
Docling Chat-Converter — local web app
Drag & drop PDFs / Word docs / etc, converts them with Docling,
extracts text + tables + images, gives you a download button.
"""

import os
import re
import socket
import uuid
import shutil
import zipfile
import webbrowser
from pathlib import Path

from fastapi import BackgroundTasks, FastAPI, UploadFile, File
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling_core.types.doc import ImageRefMode

BASE_DIR = Path(__file__).parent
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "outputs"
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

app = FastAPI(title="Docling Chat Converter")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

# Docling converter is expensive to init — do it once at startup
# Process OCR one page at a time to reduce memory pressure on local runs.
converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(
            pipeline_options=PdfPipelineOptions(ocr_batch_size=1)
        )
    }
)


def find_available_port(start_port: int = 8000, max_tries: int = 20) -> int:
    for port in range(start_port, start_port + max_tries):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    raise RuntimeError("No free local port found")


def get_host_and_port() -> tuple[str, int]:
    host = os.getenv("HOST", "127.0.0.1")
    requested_port = os.getenv("PORT", "8000")
    try:
        port = int(requested_port)
    except ValueError:
        port = 8000
    if port <= 0:
        port = 8000
    if port == 8000:
        return host, find_available_port(port)
    return host, port


def build_download_name(original_filename: str) -> str:
    if not original_filename:
        return "converted.zip"
    stem = Path(original_filename).stem
    stem = re.sub(r"[^A-Za-z0-9._-]+", "_", stem).strip("._")
    return f"converted_{stem or 'file'}.zip"


@app.get("/", response_class=HTMLResponse)
async def index():
    html_path = BASE_DIR / "static" / "index.html"
    return HTMLResponse(html_path.read_text())


@app.post("/convert")
async def convert(file: UploadFile = File(...)):
    file_id = str(uuid.uuid4())[:8]
    safe_name = file.filename.replace(" ", "_")
    upload_path = UPLOAD_DIR / f"{file_id}_{safe_name}"

    # Save uploaded file to disk
    with open(upload_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        result = converter.convert(str(upload_path))
        doc = result.document

        # Folder to hold this conversion's outputs (markdown + images)
        job_dir = OUTPUT_DIR / file_id
        job_dir.mkdir(exist_ok=True)

        download_name = build_download_name(file.filename)
        (job_dir / "download_name.txt").write_text(download_name, encoding="utf-8")

        md_path = job_dir / "document.md"
        # EMBEDDED keeps images referenced as files in an images/ subfolder
        doc.save_as_markdown(md_path, image_mode=ImageRefMode.REFERENCED)

        markdown_text = md_path.read_text()

        # Zip the whole job folder (markdown + images) for one-click download
        zip_path = OUTPUT_DIR / f"{file_id}.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for root, _, files in os.walk(job_dir):
                for fname in files:
                    fpath = Path(root) / fname
                    arcname = fpath.relative_to(job_dir)
                    zf.write(fpath, arcname)

        num_tables = len(doc.tables) if hasattr(doc, "tables") else 0
        num_images = len(doc.pictures) if hasattr(doc, "pictures") else 0

        return {
            "success": True,
            "file_id": file_id,
            "filename": file.filename,
            "download_name": download_name,
            "preview": markdown_text[:1500],
            "full_length": len(markdown_text),
            "num_tables": num_tables,
            "num_images": num_images,
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        # Clean up the raw upload, keep only the converted output
        if upload_path.exists():
            upload_path.unlink()


@app.get("/download/{file_id}")
async def download(file_id: str):
    zip_path = OUTPUT_DIR / f"{file_id}.zip"
    if not zip_path.exists():
        return {"error": "File not found"}

    job_dir = OUTPUT_DIR / file_id
    metadata_path = job_dir / "download_name.txt"
    download_name = metadata_path.read_text(encoding="utf-8").strip() if metadata_path.exists() else f"converted_{file_id}.zip"

    return FileResponse(
        zip_path,
        media_type="application/zip",
        filename=download_name,
    )


@app.post("/cleanup")
async def cleanup():
    for target_dir in (UPLOAD_DIR, OUTPUT_DIR):
        for item in target_dir.iterdir():
            if item.is_dir():
                shutil.rmtree(item)
            else:
                item.unlink()
    return {"success": True, "message": "Previous conversion residues cleared."}


@app.post("/shutdown")
async def shutdown(background_tasks: BackgroundTasks):
    background_tasks.add_task(os._exit, 0)
    return {"success": True, "message": "Server is shutting down."}


if __name__ == "__main__":
    import uvicorn

    host, port = get_host_and_port()
    url = f"http://{host}:{port}"
    print(f"Starting server at {url}")
    try:
        webbrowser.open_new_tab(url)
    except Exception:
        pass
    uvicorn.run(app, host=host, port=port)
