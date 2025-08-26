"""CRUD operations for Book model."""

from typing import Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from app.models import Book
from app.schemas import BookCreate, BookUpdate


class BookCRUD:
    """CRUD operations for Book model."""
    
    @staticmethod
    def create_book(db: Session, book: BookCreate) -> Book:
        """Create a new book in the database.
        
        Args:
            db: Database session.
            book: Book data to create.
            
        Returns:
            Book: Created book instance.
            
        Raises:
            ValueError: If book with same title already exists.
        """
        # Check if book with same title exists
        existing_book = db.query(Book).filter(Book.title == book.title).first()
        if existing_book:
            raise ValueError(f"Book with title '{book.title}' already exists")
        
        db_book = Book(**book.model_dump())
        db.add(db_book)
        db.commit()
        db.refresh(db_book)
        return db_book
    
    @staticmethod
    def get_book(db: Session, book_id: int) -> Optional[Book]:
        """Get a book by ID.
        
        Args:
            db: Database session.
            book_id: ID of the book to retrieve.
            
        Returns:
            Book or None: Book instance if found, None otherwise.
        """
        return db.query(Book).filter(Book.id == book_id).first()
    
    @staticmethod
    def get_books(
        db: Session, 
        skip: int = 0, 
        limit: int = 10,
        search: Optional[str] = None
    ) -> Tuple[list[Book], int]:
        """Get books with pagination and optional search.
        
        Args:
            db: Database session.
            skip: Number of records to skip.
            limit: Maximum number of records to return.
            search: Optional search term for title or description.
            
        Returns:
            Tuple[list[Book], int]: List of books and total count.
        """
        query = db.query(Book)
        
        # Apply search filter if provided
        if search:
            query = query.filter(
                or_(
                    Book.title.ilike(f"%{search}%"),
                    Book.description.ilike(f"%{search}%")
                )
            )
        
        total = query.count()
        books = query.offset(skip).limit(limit).all()
        
        return books, total
    
    @staticmethod
    def update_book(db: Session, book_id: int, book_update: BookUpdate) -> Optional[Book]:
        """Update a book by ID.
        
        Args:
            db: Database session.
            book_id: ID of the book to update.
            book_update: Updated book data.
            
        Returns:
            Book or None: Updated book instance if found, None otherwise.
            
        Raises:
            ValueError: If book with same title already exists.
        """
        db_book = db.query(Book).filter(Book.id == book_id).first()
        if not db_book:
            return None
        
        update_data = book_update.model_dump(exclude_unset=True)
        
        # Check for title uniqueness if title is being updated
        if "title" in update_data:
            existing_book = db.query(Book).filter(
                Book.title == update_data["title"],
                Book.id != book_id
            ).first()
            if existing_book:
                raise ValueError(f"Book with title '{update_data['title']}' already exists")
        
        for field, value in update_data.items():
            setattr(db_book, field, value)
        
        db.commit()
        db.refresh(db_book)
        return db_book
    
    @staticmethod
    def delete_book(db: Session, book_id: int) -> bool:
        """Delete a book by ID.
        
        Args:
            db: Database session.
            book_id: ID of the book to delete.
            
        Returns:
            bool: True if book was deleted, False if not found.
        """
        db_book = db.query(Book).filter(Book.id == book_id).first()
        if db_book:
            db.delete(db_book)
            db.commit()
            return True
        return False
    
    @staticmethod
    def get_books_statistics(db: Session) -> dict:
        """Get statistics about books using custom SQL query.
        
        Args:
            db: Database session.
            
        Returns:
            dict: Statistics including total count and average title length.
        """
        # Custom SQL query using SQLAlchemy ORM
        stats = db.query(
            func.count(Book.id).label('total_books'),
            func.avg(func.length(Book.title)).label('avg_title_length'),
            func.min(Book.created_at).label('oldest_book_date'),
            func.max(Book.created_at).label('newest_book_date')
        ).first()
        
        return {
            "total_books": stats.total_books or 0,
            "average_title_length": round(stats.avg_title_length or 0, 2),
            "oldest_book_date": stats.oldest_book_date,
            "newest_book_date": stats.newest_book_date
        }
    
    @staticmethod
    def create_book_with_transaction(db: Session, book: BookCreate, auto_description: bool = False) -> Book:
        """Create a book and optionally update its description in a single transaction.
        
        Args:
            db: Database session.
            book: Book data to create.
            auto_description: Whether to auto-generate description based on title.
            
        Returns:
            Book: Created and potentially updated book instance.
            
        Raises:
            ValueError: If book with same title already exists.
        """
        try:
            # Start transaction (implicit with session)
            db_book = BookCRUD.create_book(db, book)
            
            if auto_description and not book.description:
                # Update description based on title
                auto_desc = f"This is a book titled '{book.title}'"
                db_book.description = auto_desc
                db.commit()
                db.refresh(db_book)
            
            return db_book
        except Exception as e:
            db.rollback()
            raise e
