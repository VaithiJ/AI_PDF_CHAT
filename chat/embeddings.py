from sentence_transformers import SentenceTransformer
from config import settings

def load_model():
    return SentenceTransformer(settings.embedding_model)

model = load_model()

def generate_embeddings(chunks: list[str]) -> list:
    embeddings = model.encode(chunks)
    return embeddings.tolist()