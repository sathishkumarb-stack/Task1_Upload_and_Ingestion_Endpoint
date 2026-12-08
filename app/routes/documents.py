import json
import uuid
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.chunker import split_text
from app.services.parser import extract_text
from app.services.vector_store import store_chunks

router = APIRouter()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
REGISTRY_FILE = UPLOAD_DIR / "documents.json"


def load_documents() -> list[dict]:
    if not REGISTRY_FILE.exists():
        return []
    try:
        return json.loads(REGISTRY_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []


def save_documents(documents: list[dict]) -> None:
    temp_file = REGISTRY_FILE.with_suffix(".tmp")
    temp_file.write_text(
        json.dumps(documents, indent=4),
        encoding="utf-8",
    )
    temp_file.replace(REGISTRY_FILE)


@router.post("/documents", status_code=201)
async def upload_document(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required")

    original_name = Path(file.filename).name
    extension = Path(original_name).suffix.lower()

    if extension not in {".pdf", ".docx"}:
        raise HTTPException(
            status_code=415,
            detail="Only PDF and DOCX files are supported",
        )

    document_id = f"d_{uuid.uuid4().hex[:8]}"
    saved_path = UPLOAD_DIR / f"{document_id}{extension}"

    try:
        content = await file.read()
        if not content:
            raise HTTPException(status_code=400, detail="Uploaded file is empty")

        saved_path.write_bytes(content)

        extracted_text = extract_text(str(saved_path))
        if not extracted_text.strip():
            raise HTTPException(
                status_code=422,
                detail="No text found in the document",
            )

        chunks = split_text(extracted_text)
        if not chunks:
            raise HTTPException(
                status_code=422,
                detail="Document could not be split into text chunks",
            )

        chunk_count = store_chunks(
            document_id=document_id,
            file_name=original_name,
            chunks=chunks,
        )

        documents = load_documents()
        documents.append({"id": document_id, "name": original_name})
        save_documents(documents)

        return {"id": document_id, "chunks": chunk_count}

    except HTTPException:
        saved_path.unlink(missing_ok=True)
        raise
    except Exception as error:
        saved_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(error)}",
        ) from error
    finally:
        await file.close()


@router.get("/documents")
def list_documents():
    return load_documents()
