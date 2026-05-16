import asyncio
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from langchain_core.messages import HumanMessage

from app.api.schemas import PromptRequest, AgentResponse, FileListResponse, UploadResponse
from app.agent.graph import agent_graph

router = APIRouter()

STORAGE_DIR = Path("storage")
OUTPUT_DIR = Path("output")
STORAGE_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


# ─────────────────────────────────────────────
# HELPER
# ─────────────────────────────────────────────

def _extract_pdf_path(messages: list) -> Optional[str]:
    """
    Walk the message list in reverse and look for a tool message
    that contains a file path pointing to the output directory.
    Returns the filename portion only (e.g. 'resume.pdf').
    """
    for msg in reversed(messages):
        content = getattr(msg, "content", "")
        if isinstance(content, str) and "output/" in content:
            # Grab everything from 'output/' to the next whitespace / newline
            start = content.find("output/")
            fragment = content[start:].split()[0].rstrip(".,;:")
            filename = Path(fragment).name
            if (OUTPUT_DIR / filename).exists():
                return filename
    return None


def _build_initial_state(prompt: str) -> dict:
    return {
        "messages": [HumanMessage(content=prompt)],
        "user_prompt": prompt,
        "generated_html": None,
        "pdf_path": None,
        "extracted_text": None,
        "tool_output": None,
        "error": None,
        "next_action": None,
    }


# ─────────────────────────────────────────────
# 1. MAIN CHAT / AGENT ENDPOINT
# ─────────────────────────────────────────────

@router.post("/chat", response_model=AgentResponse, summary="Send a prompt to the AI PDF Agent")
async def chat(request: PromptRequest):
    """
    Primary endpoint. Routes the user prompt through the full
    LangGraph agent pipeline:

        User prompt → LangGraph → LLM reasoning → Tool calls → Response

    The agent decides on its own whether to create a PDF, read one,
    edit one, or manage files. The caller only needs to send a prompt.

    Supports multi-turn conversations via `session_id` — pass the same
    session_id across requests to maintain conversation history.
    """
    config = {"configurable": {"thread_id": request.session_id}}
    state  = _build_initial_state(request.prompt)

    try:
        loop   = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            lambda: agent_graph.invoke(state, config=config),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent error: {e}")

    # Pull the last AI message as the human-readable response
    last_msg = result["messages"][-1]
    response_text = getattr(last_msg, "content", str(last_msg))

    pdf_filename = _extract_pdf_path(result["messages"])
    download_url = f"/api/v1/download/{pdf_filename}" if pdf_filename else None

    return AgentResponse(
        response=response_text,
        pdf_filename=pdf_filename,
        download_url=download_url,
        session_id=request.session_id,
    )


# ─────────────────────────────────────────────
# 2. DIRECT PDF CREATION (no agent, fast path)
# ─────────────────────────────────────────────

@router.post("/create-pdf", summary="Create a PDF directly from an HTML string")
async def create_pdf_direct(
    html: str = Form(..., description="Full HTML content to render as PDF"),
    filename: str = Form("output.pdf", description="Output filename"),
):
    """
    Bypass the agent entirely and convert a raw HTML string to a PDF.
    Useful when your frontend already has the HTML and just needs rendering.
    """
    from app.renderer.pdf_generator import PDFGenerator
    pdf_gen = PDFGenerator()

    try:
        loop = asyncio.get_event_loop()
        output_path = await loop.run_in_executor(
            None,
            lambda: pdf_gen.from_html_string(html, filename),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {e}")

    return {
        "message": "PDF created successfully",
        "filename": output_path.name,
        "download_url": f"/api/v1/download/{output_path.name}",
    }


# ─────────────────────────────────────────────
# 3. UPLOAD A PDF (for editing / reading)
# ─────────────────────────────────────────────

@router.post("/upload", response_model=UploadResponse, summary="Upload a PDF for editing or reading")
async def upload_pdf(file: UploadFile = File(...)):
    """
    Upload an existing PDF into the storage directory so the agent
    can read, edit, and regenerate it.

    After uploading, send a prompt like:
      "Read storage/my_file.pdf and replace all revenue figures with 2025 values"
    """
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    save_path = STORAGE_DIR / file.filename
    contents  = await file.read()

    try:
        save_path.write_bytes(contents)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not save file: {e}")

    return UploadResponse(
        message="File uploaded successfully",
        filename=file.filename,
        path=str(save_path),
        size_bytes=len(contents),
    )


# ─────────────────────────────────────────────
# 4. DOWNLOAD A GENERATED PDF
# ─────────────────────────────────────────────

@router.get("/download/{filename}", summary="Download a generated PDF by filename")
async def download_pdf(filename: str):
    """
    Download any PDF from the output directory by its filename.
    The filename is returned in every /chat and /create-pdf response.
    """
    # Basic path traversal guard
    if ".." in filename or "/" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    path = OUTPUT_DIR / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"File '{filename}' not found")

    return FileResponse(
        path=str(path),
        media_type="application/pdf",
        filename=filename,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# ─────────────────────────────────────────────
# 5. PREVIEW A PDF IN BROWSER (inline)
# ─────────────────────────────────────────────

@router.get("/preview/{filename}", summary="Preview a PDF inline in the browser")
async def preview_pdf(filename: str):
    """
    Same as /download but served inline so the browser renders it
    instead of triggering a download. Useful for frontend preview panels.
    """
    if ".." in filename or "/" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    path = OUTPUT_DIR / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"File '{filename}' not found")

    return FileResponse(
        path=str(path),
        media_type="application/pdf",
        filename=filename,
        headers={"Content-Disposition": f'inline; filename="{filename}"'},
    )


# ─────────────────────────────────────────────
# 6. LIST ALL OUTPUT FILES
# ─────────────────────────────────────────────

@router.get("/files", response_model=FileListResponse, summary="List all generated files")
async def list_output_files():
    """
    Returns every file currently in the output directory with
    its size, and a ready-to-use download URL.
    """
    files = []
    for f in sorted(OUTPUT_DIR.iterdir()):
        if f.is_file():
            files.append({
                "filename":     f.name,
                "size_bytes":   f.stat().st_size,
                "download_url": f"/api/v1/download/{f.name}",
                "preview_url":  f"/api/v1/preview/{f.name}",
            })

    return FileListResponse(files=files, total=len(files))


# ─────────────────────────────────────────────
# 7. LIST UPLOADED (STORAGE) FILES
# ─────────────────────────────────────────────

@router.get("/storage", summary="List uploaded PDFs available for editing")
async def list_storage_files():
    """
    Lists files in the storage directory — i.e. PDFs that were
    uploaded for reading or editing.
    """
    files = []
    for f in sorted(STORAGE_DIR.iterdir()):
        if f.is_file():
            files.append({
                "filename":   f.name,
                "size_bytes": f.stat().st_size,
                "path":       str(f),
            })

    return {"files": files, "total": len(files)}


# ─────────────────────────────────────────────
# 8. DELETE A FILE
# ─────────────────────────────────────────────

@router.delete("/files/{filename}", summary="Delete a file from output or storage")
async def delete_file(filename: str):
    """
    Delete a file by name. Checks both the output and storage directories.
    """
    if ".." in filename or "/" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    for directory in [OUTPUT_DIR, STORAGE_DIR]:
        path = directory / filename
        if path.exists():
            path.unlink()
            return {"message": f"Deleted '{filename}' from {directory.name}/"}

    raise HTTPException(status_code=404, detail=f"File '{filename}' not found")


# ─────────────────────────────────────────────
# 9. RENAME A FILE
# ─────────────────────────────────────────────

@router.patch("/files/{filename}/rename", summary="Rename a file")
async def rename_file(filename: str, new_name: str):
    """
    Rename a file in the output or storage directory.
    Pass the new filename as a query parameter: ?new_name=report_v2.pdf
    """
    for bad in ["..", "/", "\\"]:
        if bad in filename or bad in new_name:
            raise HTTPException(status_code=400, detail="Invalid filename")

    for directory in [OUTPUT_DIR, STORAGE_DIR]:
        old_path = directory / filename
        if old_path.exists():
            new_path = directory / new_name
            if new_path.exists():
                raise HTTPException(status_code=409, detail=f"'{new_name}' already exists")
            old_path.rename(new_path)
            return {
                "message":      f"Renamed '{filename}' → '{new_name}'",
                "old_name":     filename,
                "new_name":     new_name,
                "download_url": f"/api/v1/download/{new_name}",
            }

    raise HTTPException(status_code=404, detail=f"File '{filename}' not found")


# ─────────────────────────────────────────────
# 10. READ / EXTRACT TEXT FROM A PDF
# ─────────────────────────────────────────────

@router.get("/read/{filename}", summary="Extract text from a stored or generated PDF")
async def read_pdf(filename: str):
    """
    Extract and return raw text from any PDF in output/ or storage/.
    Useful for debugging, previewing content before editing,
    or feeding text into another prompt.
    """
    if ".." in filename or "/" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    path = None
    for directory in [OUTPUT_DIR, STORAGE_DIR]:
        candidate = directory / filename
        if candidate.exists():
            path = candidate
            break

    if path is None:
        raise HTTPException(status_code=404, detail=f"File '{filename}' not found")

    from app.pdf_reader.reader import PDFReader
    reader = PDFReader()

    try:
        loop = asyncio.get_event_loop()
        data = await loop.run_in_executor(
            None,
            lambda: reader.extract_with_metadata(str(path)),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not read PDF: {e}")

    return {
        "filename":   filename,
        "page_count": data["page_count"],
        "metadata":   data["metadata"],
        "text":       data["text"],
    }


# ─────────────────────────────────────────────
# 11. HEALTH CHECK
# ─────────────────────────────────────────────

@router.get("/health", summary="Health check")
async def health():
    """Returns service status and directory stats."""
    return {
        "status":        "ok",
        "output_files":  len(list(OUTPUT_DIR.iterdir())),
        "storage_files": len(list(STORAGE_DIR.iterdir())),
    }