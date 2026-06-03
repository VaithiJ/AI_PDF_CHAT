from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import asyncio
from embeddings import generate_embeddings
from vector_store import search_similar_across_pdfs
from ai_service import stream_answer
from models import User, Pdf
from deps import get_db, get_current_user

router = APIRouter(prefix="/chat", tags=["chat"])

class ChatRequest(BaseModel):
    question: str

@router.post("/")
async def chat(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    # get all pdf_ids belonging to current user
    result = await db.execute(
        select(Pdf).where(Pdf.owner_id == current_user.id)
    )
    user_pdfs = result.scalars().all()

    if not user_pdfs:
        raise HTTPException(status_code=404, detail="No PDFs uploaded yet")

    # get pdf_ids list
    pdf_ids = [f"{current_user.id}_{pdf.filename.replace('.pdf', '')}" for pdf in user_pdfs]

    # embed question
    q_embedding = await asyncio.to_thread(generate_embeddings, [request.question])

    # search across all user's PDFs
    chunks = search_similar_across_pdfs(q_embedding[0], pdf_ids)

    if not chunks:
        raise HTTPException(status_code=404, detail="No relevant content found")

    return StreamingResponse(
        stream_answer(request.question, chunks),
        media_type="text/plain"
    )