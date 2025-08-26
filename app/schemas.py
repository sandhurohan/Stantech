from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class BookBase(BaseModel):
    """Base schema for Book with common attributes."""
    
    title: str = Field(..., min_length=1, max_length=255, description="Title of the book")
    description: Optional[str] = Field(None, description="Description of the book")


class BookCreate(BookBase):
    """Schema for creating a new book."""
    pass


class BookUpdate(BaseModel):
    """Schema for updating an existing book."""
    
    title: Optional[str] = Field(None, min_length=1, max_length=255, description="Title of the book")
    description: Optional[str] = Field(None, description="Description of the book")


class BookResponse(BookBase):
    """Schema for book response with all fields."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(..., description="Unique identifier for the book")
    created_at: datetime = Field(..., description="Timestamp when the book was created")


class BookListResponse(BaseModel):
    """Schema for paginated book list response."""
    
    books: list[BookResponse] = Field(..., description="List of books")
    total: int = Field(..., description="Total number of books")
    page: int = Field(..., description="Current page number")
    per_page: int = Field(..., description="Number of books per page")
    total_pages: int = Field(..., description="Total number of pages")


class ErrorResponse(BaseModel):
    """Schema for error responses."""
    
    detail: str = Field(..., description="Error message")
    status_code: int = Field(..., description="HTTP status code")
