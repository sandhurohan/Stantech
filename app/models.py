"""SQLAlchemy models for the FastAPI CRUD service."""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()


class Book(Base):
    """Book model representing a book entity in the database."""
    
    __tablename__ = "books"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(255), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    __table_args__ = (
        UniqueConstraint('title', name='uq_book_title'),
    )
    
    def __repr__(self) -> str:
        """String representation of the Book model."""
        return f"<Book(id={self.id}, title='{self.title}')>"
