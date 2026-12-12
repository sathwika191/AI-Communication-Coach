
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


# Project paths
RAG_DIR = Path(__file__).parent
DOCUMENTS_DIR = RAG_DIR / "documents"
DB_DIR = RAG_DIR.parent / "chroma_db"

# Load embedding model
print("Loading embedding model...")

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

# Initialize ChromaDB
client = chromadb.PersistentClient(
    path=str(DB_DIR)
)

# Create or retrieve collection
collection = client.get_or_create_collection(
    name="communication_knowledge"
)


def split_into_chunks(text, chunk_size=100, overlap=20):
    """
    Split text into chunks using word counts.
    """

    words = text.split()

    chunks = []

    start = 0

    while start < len(words):

        end = start + chunk_size

        chunk = " ".join(words[start:end])

        chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def ingest_documents():

    documents = []
    embeddings = []
    ids = []
    metadatas = []

    for file_path in DOCUMENTS_DIR.glob("*.txt"):

        print(f"Reading: {file_path.name}")

        text = file_path.read_text(
            encoding="utf-8"
        )

        chunks = split_into_chunks(text)

        for index, chunk in enumerate(chunks):

            embedding = embedding_model.encode(
                chunk
            ).tolist()

            documents.append(chunk)
            embeddings.append(embedding)

            ids.append(
                f"{file_path.stem}_{index}"
            )

            metadatas.append({
                "source": file_path.name,
                "chunk": index
            })

    if not documents:
        print("No documents found!")
        return

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print("\nIngestion completed!")
    print(f"Documents/chunks stored: {len(documents)}")


if __name__ == "__main__":
    ingest_documents()
