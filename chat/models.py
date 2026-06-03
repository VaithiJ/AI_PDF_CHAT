from database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey, DateTime, Integer
from sqlalchemy.sql import func

class User(Base):
    __tablename__ = "users"

    id:       Mapped[int] = mapped_column(primary_key=True)
    name:     Mapped[str] = mapped_column(String(100))
    email:    Mapped[str] = mapped_column(String(200), unique=True)
    password: Mapped[str] = mapped_column(String(200))

    pdfs: Mapped[list["Pdf"]] = relationship("Pdf", back_populates="owner")

class Pdf(Base):
    __tablename__ = "pdfs"

    id:            Mapped[int]      = mapped_column(primary_key=True)
    filename:      Mapped[str]      = mapped_column(String(200))
    original_name: Mapped[str]      = mapped_column(String(200))
    chunk_count:   Mapped[int]      = mapped_column(Integer, default=0)
    uploaded_at:   Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())
    owner_id:      Mapped[int]      = mapped_column(ForeignKey("users.id"))

    owner: Mapped["User"] = relationship("User", back_populates="pdfs")