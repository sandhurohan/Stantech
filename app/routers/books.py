"""FastAPI router for book CRUD operations."""

import math
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.crud import BookCRUD
from app.schemas import BookCreate, BookUpdate, BookResponse, BookListResponse, ErrorResponse

router = APIRouter(
    prefix="/items",
    tags=["books"],
    responses={404: {"model": ErrorResponse}}
)


@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def create_book(
    book: BookCreate,
    auto_description: bool = Query(False, description="Auto-generate description if not provided"),
    db: Session = Depends(get_db)
) -> BookResponse:
    """Create a new book.
    
    Args:
        book: Book data to create.
        auto_description: Whether to auto-generate description.
        db: Database session.
        
    Returns:
        BookResponse: Created book data.
        
    Raises:
        HTTPException: 400 if book with same title already exists.
    """
    try:
        if auto_description:
            db_book = BookCRUD.create_book_with_transaction(db, book, auto_description=True)
        else:
            db_book = BookCRUD.create_book(db, book)
        return BookResponse.model_validate(db_book)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/", response_model=BookListResponse)
async def get_books(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search term for title or description"),
    db: Session = Depends(get_db)
) -> BookListResponse:
    """Get all books with pagination and optional search.
    
    Args:
        page: Page number (1-based).
        per_page: Number of items per page.
        search: Optional search term.
        db: Database session.
        
    Returns:
        BookListResponse: Paginated list of books.
    """
    skip = (page - 1) * per_page
    books, total = BookCRUD.get_books(db, skip=skip, limit=per_page, search=search)
    
    total_pages = math.ceil(total / per_page) if total > 0 else 1
    
    return BookListResponse(
        books=[BookResponse.model_validate(book) for book in books],
        total=total,
        page=page,
        per_page=per_page,
        total_pages=total_pages
    )


@router.get("/{book_id}", response_model=BookResponse)
async def get_book(book_id: int, db: Session = Depends(get_db)) -> BookResponse:
    """Get a book by ID.
    
    Args:
        book_id: ID of the book to retrieve.
        db: Database session.
        
    Returns:
        BookResponse: Book data.
        
    Raises:
        HTTPException: 404 if book not found.
    """
    db_book = BookCRUD.get_book(db, book_id=book_id)
    if db_book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with id {book_id} not found"
        )
    return BookResponse.model_validate(db_book)


@router.put("/{book_id}", response_model=BookResponse)
async def update_book(
    book_id: int,
    book_update: BookUpdate,
    db: Session = Depends(get_db)
) -> BookResponse:
    """Update a book by ID.
    
    Args:
        book_id: ID of the book to update.
        book_update: Updated book data.
        db: Database session.
        
    Returns:
        BookResponse: Updated book data.
        
    Raises:
        HTTPException: 404 if book not found, 400 if title already exists.
    """
    try:
        db_book = BookCRUD.update_book(db, book_id=book_id, book_update=book_update)
        if db_book is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Book with id {book_id} not found"
            )
        return BookResponse.model_validate(db_book)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.patch("/{book_id}", response_model=BookResponse)
async def patch_book(
    book_id: int,
    book_update: BookUpdate,
    db: Session = Depends(get_db)
) -> BookResponse:
    """Partially update a book by ID (alias for PUT).
    
    Args:
        book_id: ID of the book to update.
        book_update: Updated book data.
        db: Database session.
        
    Returns:
        BookResponse: Updated book data.
        
    Raises:
        HTTPException: 404 if book not found, 400 if title already exists.
    """
    return await update_book(book_id, book_update, db)


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: int, db: Session = Depends(get_db)) -> None:
    """Delete a book by ID.
    
    Args:
        book_id: ID of the book to delete.
        db: Database session.
        
    Raises:
        HTTPException: 404 if book not found.
    """
    success = BookCRUD.delete_book(db, book_id=book_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with id {book_id} not found"
        )


@router.get("/stats/summary", response_model=dict)
async def get_books_statistics(db: Session = Depends(get_db)) -> dict:
    """Get statistics about books using custom SQL query.
    
    Args:
        db: Database session.
        
    Returns:
        dict: Statistics about books.
    """
    return BookCRUD.get_books_statistics(db)
