"""Step 3: turn every chunk into an embedding and store it in ChromaDB."""
import time

import chromadb
import ollama

from ingest import load_and_chunk

EMBED_MODEL = "nomic-embed-text"
DB_PATH = "chroma_db"
COLLECTION_NAME = "kestrel_docs"


def embed_documents(texts: list[str]) -> list[list[float]]:
    response = ollama.embed(model=EMBED_MODEL, input=[f"search_document: {t}" for t in texts])
    return response["embeddings"]


def embed_query(question: str) -> list[float]:
    return ollama.embed(model=EMBED_MODEL, input=f"search_query: {question}")["embeddings"][0]


def get_collection():
    client = chromadb.PersistentClient(path=DB_PATH)
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=None,
        metadata={"hnsw:space": "cosine"},
    )


def build_index() -> int:
    collection = get_collection()
    existing_ids = collection.get()["ids"]
    if existing_ids:
        collection.delete(ids=existing_ids)

    chunks = load_and_chunk()
    texts = [c.text for c in chunks]
    collection.add(
        ids=[c.id for c in chunks],
        documents=texts,
        embeddings=embed_documents(texts),
        metadatas=[{"source": c.source, "page": c.page or 0} for c in chunks],
    )
    return collection.count()


if __name__ == "__main__":
    start = time.perf_counter()
    count = build_index()
    print(f"Stored {count} chunks in ChromaDB in {time.perf_counter() - start:.1f} seconds.\n")

    question = "Can I send back a sofa I don't like?"
    results = get_collection().query(query_embeddings=[embed_query(question)], n_results=3)

    print(f"Test question: {question}")
    print("The 3 closest chunks:")
    for text, meta, distance in zip(results["documents"][0], results["metadatas"][0],
                                    results["distances"][0]):
        page = f", page {meta['page']}" if meta["page"] else ""
        print(f"\n  distance {distance:.3f} | {meta['source']}{page}")
        print(f"  {text[:150]}...")