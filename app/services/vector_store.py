from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

DB_PATH = Path("chroma_db")
DB_PATH.mkdir(parents=True, exist_ok=True)

client = chromadb.PersistentClient(path=str(DB_PATH))
collection = client.get_or_create_collection(name="uploaded_documents")

# The first run downloads this embedding model.
embedding_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


def store_chunks(document_id: str, file_name: str, chunks: list[str]) -> int:
    """Embed and persist chunks in ChromaDB."""
    if not chunks:
        return 0

    embeddings = embedding_model.encode(
        chunks,
        convert_to_numpy=True,
        show_progress_bar=False,
    ).tolist()

    ids = [f"{document_id}_chunk_{index}" for index in range(len(chunks))]
    metadatas = [
        {
            "document_id": document_id,
            "file_name": file_name,
            "chunk_index": index,
        }
        for index in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas,
    )
    return len(chunks)


def get_collection():
    """Return the persistent ChromaDB collection."""
    return collection
