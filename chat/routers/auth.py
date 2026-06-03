from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from database import AsyncSessionLocal
from models import User
from schemas import UserCreate, UserOut, LoginRequest, Token
from deps import get_db, get_current_user
from auth import verify_password, create_access_token, hash_password
router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut)
async def register(user: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == user.email ))
    if result:
        existing_user = result.scalar_one_or_none()
        if existing_user:
            raise HTTPException(status_code=400, detail='Email already exisits')
    db_user = User(name = user.name, email = user.email, password = hash_password(user.password))
    db.add(db_user)
    await db.flush()

    result = await db.execute(select(User).where(User.id == db_user.id).options(selectinload(User.pdfs)))
    if result:
        return result.scalar_one()
    
@router.post("/login", response_model=Token)
async def login(user : LoginRequest, db : AsyncSession = Depends(get_db)):

    result = await db.execute(select(User).where(User.email== user.email))
    userr = result.scalar_one_or_none()

    if not userr or not verify_password(user.password, userr.password):
        raise HTTPException(status_code=400, detail="Invalid login")
    
    token = create_access_token({"sub": str(userr.id)})
    return {"access_token": token, "token_type": "bearer"}





