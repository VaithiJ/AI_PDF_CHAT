from fastapi import APIRouter, UploadFile, File, HTTPException
import asyncio
import shutil
import os
from pdf_processor import extract_text, split_into_chunks
from embeddings import generate_embeddings
from vector_store import store_chunks, pdf_exists

router = APIRouter(prefix="/upload", tags=["upload"])

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

@router.post("/")
async def upload_pdf(file: UploadFile = File(...)):
    # check file is PDF
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files allowed")

    # check file size
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large. Max 10MB allowed")
    await file.seek(0)  # reset after reading

    # clean filename — replace spaces with underscores
    clean_filename = file.filename.replace(" ", "_")
    pdf_id = clean_filename.replace(".pdf", "")

    # check if already uploaded
    if pdf_exists(pdf_id):
        return {
            "message": "PDF already uploaded and processed",
            "filename": clean_filename,
        }

    # save file
    os.makedirs("uploads", exist_ok=True)
    file_path = f"uploads/{clean_filename}"
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # process
    text = await asyncio.to_thread(extract_text, file_path)
    if not text:
        raise HTTPException(status_code=400, detail="Could not extract text from PDF")

    chunks = await asyncio.to_thread(split_into_chunks, text)
    embeddings = await asyncio.to_thread(generate_embeddings, chunks)
    store_chunks(chunks, embeddings, pdf_id)

    return {
        "message": "PDF uploaded and processed",
        "filename": clean_filename,
        "chunks": len(chunks)
    }

@router.get("/list")
async def list_pdfs():
    os.makedirs("uploads", exist_ok=True)
    files = [f for f in os.listdir("uploads") if f.endswith(".pdf")]
    return {"pdfs": files, "total": len(files)}