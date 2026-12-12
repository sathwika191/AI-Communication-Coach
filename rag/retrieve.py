
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


# Get project paths
RAG_DIR = Path(__file__).parent
DB_DIR = RAG_DIR.parent / "chroma_db"


# Load embedding model
print("Loading embedding model...")

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)


# Connect to persistent ChromaDB
client = chromadb.PersistentClient(
    path=str(DB_DIR)
)


# Get existing collection
collection = client.get_collection(
    name="communication_knowledge"
)


def retrieve_documents(question, top_k=2):

    # Convert user question into an embedding
    question_embedding = embedding_model.encode(
        question
    ).tolist()

    # Search for similar vectors in ChromaDB
    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=top_k
    )

    return results


if __name__ == "__main__":

    question = "what is terraform"

    results = retrieve_documents(
        question,
        top_k=2
    )

    print("\nUser question:")
    print(question)

    print("\nRetrieved documents:")

    for document in results["documents"][0]:
        print("\n---")
        print(document)

    print("\nSimilarity distances:")

    for distance in results["distances"][0]:
        print(distance)
