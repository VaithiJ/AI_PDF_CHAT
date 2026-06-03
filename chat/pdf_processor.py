from pypdf import PdfReader
from config import settings

def extract_text(file_path: str) -> str:
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text.strip()

def split_into_chunks(text: str) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + settings.chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += settings.chunk_size - settings.chunk_overlap
    return chunks
