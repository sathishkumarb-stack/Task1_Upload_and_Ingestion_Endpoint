# Task 1 – Upload and Ingestion Endpoint

FastAPI application that accepts PDF and DOCX documents, extracts text, splits it into chunks, creates embeddings, and stores the chunks in persistent ChromaDB.

## Project structure

```text
app/
  main.py
  routes/
    documents.py
  services/
    parser.py
    chunker.py
    vector_store.py
uploads/
chroma_db/             # created automatically
tests/
requirements.txt
```

## 1. Create and activate a Python 3.12 virtual environment (Windows PowerShell)

```powershell
py -3.12 -m venv venv312
.\venv312\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The first vector-store import downloads the `all-MiniLM-L6-v2` embedding model. Internet access is needed for this first download.

## 2. Run the API

From the project root:

```powershell
uvicorn app.main:app --reload
```

Open the interactive API documentation:

- http://127.0.0.1:8000/docs

## 3. Endpoints

### POST /documents

Upload a `.pdf` or `.docx` file using multipart form field `file`.

Successful response (HTTP 201):

```json
{
  "id": "d_12345678",
  "chunks": 64
}
```

Other file extensions are rejected with HTTP 415.

### GET /documents

Returns the uploaded document list:

```json
[
  {
    "id": "d_12345678",
    "name": "policy.pdf"
  }
]
```

### GET /

Health check.

## 4. Test quickly

Use `/docs` to try `POST /documents` and `GET /documents`. Upload a real text-based PDF or DOCX. Image-only scanned PDFs may not contain extractable text and can return HTTP 422.

## Notes

- Uploaded source files are stored in `uploads/`.
- ChromaDB persists embeddings in `chroma_db/`.
- Document listing metadata is stored in `uploads/documents.json`.
- Do not commit uploaded documents, the virtual environment, or the ChromaDB database.
