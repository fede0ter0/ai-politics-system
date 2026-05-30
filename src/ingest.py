"""
Ingests the party program PDF into ChromaDB.
Splits by section, stores with metadata for retrieval.
"""

import re
import chromadb
from pypdf import PdfReader
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "chroma_db"
COLLECTION_NAME = "programa_via_socialista"


def extract_text(pdf_path: Path) -> str:
    reader = PdfReader(str(pdf_path))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def chunk_text(text: str, chunk_size: int = 900, overlap: int = 150) -> list[dict]:
    """Split text into overlapping chunks by word boundaries."""
    words = text.split()
    chunks = []
    i = 0
    char_pos = 0

    while i < len(words):
        chunk_words = words[i: i + chunk_size // 5]
        chunk_text_str = " ".join(chunk_words)
        chunks.append({"text": chunk_text_str, "char_start": char_pos})
        char_pos += len(chunk_text_str)
        step = max(1, (chunk_size - overlap) // 5)
        i += step

    return chunks


def get_or_create_collection() -> chromadb.Collection:
    client = chromadb.PersistentClient(path=str(DB_PATH))
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def ingest_pdf(pdf_path: Path, force: bool = False) -> int:
    collection = get_or_create_collection()

    if collection.count() > 0 and not force:
        print(f"Collection already has {collection.count()} chunks. Skipping ingestion.")
        return collection.count()

    print(f"Ingesting {pdf_path}...")
    text = extract_text(pdf_path)
    chunks = chunk_text(text)

    ids = [f"programa_{i}" for i in range(len(chunks))]
    documents = [c["text"] for c in chunks]
    metadatas = [{"source": "programa_via_socialista", "authority": "document", "chunk_index": i} for i, c in enumerate(chunks)]

    collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
    print(f"Ingested {len(chunks)} chunks.")
    return len(chunks)


def add_knowledge_entry(text: str, author: str, role: str, topic: str = "") -> str:
    """Add a director or activist contribution to the knowledge base."""
    collection = get_or_create_collection()

    # authority weight: directors > activists
    authority = "director" if role == "director" else "activist"
    entry_id = f"{authority}_{author}_{abs(hash(text)) % 100000}"

    collection.upsert(
        ids=[entry_id],
        documents=[text],
        metadatas=[{
            "source": "community_input",
            "authority": authority,
            "author": author,
            "topic": topic,
        }],
    )
    return entry_id


if __name__ == "__main__":
    pdf = Path(__file__).parent.parent / "data" / "programa.pdf"
    ingest_pdf(pdf, force=True)
