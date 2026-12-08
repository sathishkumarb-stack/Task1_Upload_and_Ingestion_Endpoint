from fastapi import FastAPI
from app.routes.documents import router as documents_router

app = FastAPI(
    title="Document Upload and Ingestion API",
    description="Upload PDF/DOCX files, extract text, chunk, embed, and store them.",
    version="1.0.0",
)

app.include_router(documents_router)


@app.get("/")
def root():
    return {"message": "Document Ingestion API is running"}
