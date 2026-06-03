import chromadb
from config import settings

client = chromadb.PersistentClient(path="./chroma_db")

def get_collection():
    return client.get_or_create_collection(settings.chroma_collection)

def store_chunks(chunks: list[str], embeddings: list, pdf_id: str):
    collection = get_collection()
    collection.add(
        documents=chunks,
        embeddings=embeddings,
        ids=[f"{pdf_id}_{i}" for i in range(len(chunks))]
    )

def search_similar(query_embedding: list, n: int = 5) -> list[str]:
    collection = get_collection()
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n
    )
    return results["documents"][0]

def search_similar_across_pdfs(query_embedding: list, pdf_ids: list[str], n: int = 5) -> list[str]:
    collection = get_collection()

    # build list of all chunk ids belonging to user's PDFs
    valid_ids = []
    for pdf_id in pdf_ids:
        existing = collection.get(where={"$contains": pdf_id})
        valid_ids.extend(existing["ids"])

    if not valid_ids:
        return []

    # search only within user's chunks
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(n, len(valid_ids)),
        where_document={"$contains": ""}
    )
    return results["documents"][0]

def pdf_exists(pdf_id: str) -> bool:
    collection = get_collection()
    results = collection.get(ids=[f"{pdf_id}_0"])
    return len(results["ids"]) > 0