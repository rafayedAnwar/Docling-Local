# Docling Chat Converter

A local web app for converting documents into Markdown with downloadable
embedded images. Just clone this repo in any folder, click on `start.bat` and everything else is set up automatically!

## Quick start

```bash
cd docling-app
start.bat
```

`start.bat` will:
- create the virtual environment if needed
- install `requirements.txt` once
- launch the app and open it in the browser
- allow the app to close cleanly when you stop it from the web UI

> Python and pip must already be installed on the machine. `start.bat` does
> not install them.

## Optional

If you already have a working Python setup, you can also run:

```bash
python main.py
```

## What it does

- Drag and drop documents like PDF, DOCX, PPTX, XLSX, images, or HTML
- Convert them on your local machine via Docling
- Preview the first part of the output and see table/image counts
- Download a `.zip` with `document.md` and extracted images
- Clear previous conversion residues or shut down the app from the page

## Notes

- Everything runs locally; no data leaves your PC.
- The first run downloads Docling models once, then caches them.
- Uploaded source files are deleted after conversion; outputs stay in `outputs/`.
