# Docling Chat Converter

A local, chat-style web app: drag & drop a PDF / Word doc / etc, it runs
Docling on the backend, and gives you a download button for the converted
Markdown + extracted images. Runs fully offline once dependencies are installed.

## Setup

```bash
cd docling-app
python -m venv venv
source venv/bin/activate        # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

First run of Docling will download its layout/OCR models (a few hundred MB,
one-time, cached locally afterward).

## Run

```bash
python main.py
```

Then open **http://127.0.0.1:8000** in your browser.

## What it does

1. Drag a file (PDF, DOCX, PPTX, XLSX, images, HTML, etc.) into the dropzone.
2. Backend saves it, runs it through Docling's `DocumentConverter`.
3. Docling extracts text, preserves table structure, and pulls out embedded
   images into an `images/` folder next to the markdown.
4. You get a chat-style preview of the first 1500 characters, plus counts of
   tables/images found.
5. Click **Download** to get a `.zip` containing `document.md` and its
   `images/` folder.

## Notes

- Everything runs locally — no data leaves your machine, no API keys needed.
- Large PDFs (100+ pages) or scanned/OCR-heavy documents will take longer;
  a GPU will speed this up significantly but isn't required.
- Uploaded files are deleted from disk immediately after conversion; only
  the converted output is kept in `outputs/`.
- To also caption extracted images with a vision model later, you'd add a
  post-processing step in `/convert` that sends each image in
  `doc.pictures` to a vision model and splices the caption into the
  markdown near the image reference.
