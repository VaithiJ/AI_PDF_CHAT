from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from database import engine, Base
from routers import chat, upload, auth

@asynccontextmanager
async def lifespan(app: FastAPI):
    # create DB tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # create folders
    os.makedirs("uploads", exist_ok=True)
    os.makedirs("chroma_db", exist_ok=True)
    yield

app = FastAPI(
    lifespan=lifespan,
    title="AI PDF Chat",
    description="Upload PDFs and ask questions using AI",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(upload.router)
app.include_router(chat.router)

@app.get("/")
async def home():
    return {"message": "AI PDF Chat Running"}