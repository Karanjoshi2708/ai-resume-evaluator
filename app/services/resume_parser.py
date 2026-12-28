import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile

from app.core.config import MAX_UPLOAD_MB
from resume_pars import read_resume


UPLOAD_FOLDER = Path("uploads")
ALLOWED_EXTENSIONS = {".pdf", ".docx"}


def save_upload(file: UploadFile) -> tuple[Path, str]:
    extension = Path(file.filename or "").suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format. Upload a PDF or DOCX file.",
        )

    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid.uuid4().hex}{extension}"
    destination = UPLOAD_FOLDER / safe_name

    size = 0
    with destination.open("wb") as output:
        while chunk := file.file.read(1024 * 1024):
            size += len(chunk)
            if size > MAX_UPLOAD_MB * 1024 * 1024:
                destination.unlink(missing_ok=True)
                raise HTTPException(
                    status_code=413,
                    detail=f"File is larger than {MAX_UPLOAD_MB} MB",
                )
            output.write(chunk)

    if size == 0:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail="The uploaded file is empty")

    try:
        text = read_resume(destination)
    except Exception as exc:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail="The document is unreadable") from exc

    if not text.strip():
        destination.unlink(missing_ok=True)
        raise HTTPException(
            status_code=400,
            detail="No readable text was found in the document",
        )

    return destination, safe_name
