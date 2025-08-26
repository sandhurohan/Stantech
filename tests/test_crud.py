"""Unit tests for CRUD operations."""

import pytest
from sqlalchemy.orm import Session
from app.crud import BookCRUD
from app.schemas import BookCreate, BookUpdate
from app.models import Book


class TestBookCRUD:
    """Test class for Book CRUD operations."""
    
    def test_create_book_success(self, db_session: Session):
        """Test successful book creation."""
        book_data = BookCreate(title="Test Book", description="Test description")
        book = BookCRUD.create_book(db_session, book_data)
        
        assert book.id is not None
        assert book.title == "Test Book"
        assert book.description == "Test description"
        assert book.created_at is not None
    
    def test_create_book_duplicate_title_raises_error(self, db_session: Session):
        """Test that creating a book with duplicate title raises error."""
        book_data = BookCreate(title="Duplicate Title", description="First book")
        BookCRUD.create_book(db_session, book_data)
        
        # Try to create another book with same title
        duplicate_book_data = BookCreate(title="Duplicate Title", description="Second book")
        with pytest.raises(ValueError, match="Book with title 'Duplicate Title' already exists"):
            BookCRUD.create_book(db_session, duplicate_book_data)
    
    def test_get_book_by_id_success(self, db_session: Session):
        """Test getting a book by ID."""
        book_data = BookCreate(title="Get Test Book", description="Get test description")
        created_book = BookCRUD.create_book(db_session, book_data)
        
        retrieved_book = BookCRUD.get_book(db_session, created_book.id)
        
        assert retrieved_book is not None
        assert retrieved_book.id == created_book.id
        assert retrieved_book.title == "Get Test Book"
    
    def test_get_book_by_id_not_found(self, db_session: Session):
        """Test getting a non-existent book by ID."""
        book = BookCRUD.get_book(db_session, 999)
        assert book is None
    
    def test_get_books_pagination(self, db_session: Session):
        """Test getting books with pagination."""
        # Create multiple books
        for i in range(5):
            book_data = BookCreate(title=f"Book {i}", description=f"Description {i}")
            BookCRUD.create_book(db_session, book_data)
        
        # Test pagination
        books, total = BookCRUD.get_books(db_session, skip=1, limit=2)
        
        assert len(books) == 2
        assert total == 5
        assert books[0].title == "Book 1"
        assert books[1].title == "Book 2"
    
    def test_get_books_search(self, db_session: Session):
        """Test searching books by title and description."""
        # Create test books
        BookCRUD.create_book(db_session, BookCreate(title="Python Programming", description="Learn Python"))
        BookCRUD.create_book(db_session, BookCreate(title="Java Basics", description="Introduction to Java"))
        BookCRUD.create_book(db_session, BookCreate(title="Web Development", description="Python web frameworks"))
        
        # Search by title
        books, total = BookCRUD.get_books(db_session, search="Python")
        assert total == 2  # "Python Programming" and "Web Development" (description contains Python)
        
        # Search by description
        books, total = BookCRUD.get_books(db_session, search="Java")
        assert total == 1
        assert books[0].title == "Java Basics"
    
    def test_update_book_success(self, db_session: Session):
        """Test successful book update."""
        book_data = BookCreate(title="Original Title", description="Original description")
        created_book = BookCRUD.create_book(db_session, book_data)
        
        update_data = BookUpdate(title="Updated Title", description="Updated description")
        updated_book = BookCRUD.update_book(db_session, created_book.id, update_data)
        
        assert updated_book is not None
        assert updated_book.title == "Updated Title"
        assert updated_book.description == "Updated description"
    
    def test_update_book_partial(self, db_session: Session):
        """Test partial book update."""
        book_data = BookCreate(title="Original Title", description="Original description")
        created_book = BookCRUD.create_book(db_session, book_data)
        
        # Update only title
        update_data = BookUpdate(title="Updated Title Only")
        updated_book = BookCRUD.update_book(db_session, created_book.id, update_data)
        
        assert updated_book is not None
        assert updated_book.title == "Updated Title Only"
        assert updated_book.description == "Original description"  # Should remain unchanged
    
    def test_update_book_not_found(self, db_session: Session):
        """Test updating a non-existent book."""
        update_data = BookUpdate(title="Updated Title")
        updated_book = BookCRUD.update_book(db_session, 999, update_data)
        assert updated_book is None
    
    def test_update_book_duplicate_title_raises_error(self, db_session: Session):
        """Test that updating to a duplicate title raises error."""
        # Create two books
        book1_data = BookCreate(title="Book One", description="First book")
        book2_data = BookCreate(title="Book Two", description="Second book")
        book1 = BookCRUD.create_book(db_session, book1_data)
        book2 = BookCRUD.create_book(db_session, book2_data)
        
        # Try to update book2 title to book1's title
        update_data = BookUpdate(title="Book One")
        with pytest.raises(ValueError, match="Book with title 'Book One' already exists"):
            BookCRUD.update_book(db_session, book2.id, update_data)
    
    def test_delete_book_success(self, db_session: Session):
        """Test successful book deletion."""
        book_data = BookCreate(title="Delete Me", description="To be deleted")
        created_book = BookCRUD.create_book(db_session, book_data)
        
        success = BookCRUD.delete_book(db_session, created_book.id)
        assert success is True
        
        # Verify book is deleted
        deleted_book = BookCRUD.get_book(db_session, created_book.id)
        assert deleted_book is None
    
    def test_delete_book_not_found(self, db_session: Session):
        """Test deleting a non-existent book."""
        success = BookCRUD.delete_book(db_session, 999)
        assert success is False
    
    def test_get_books_statistics(self, db_session: Session):
        """Test getting book statistics with custom SQL query."""
        # Create test books with different title lengths
        BookCRUD.create_book(db_session, BookCreate(title="Short", description="Short title"))
        BookCRUD.create_book(db_session, BookCreate(title="Medium Length Title", description="Medium title"))
        BookCRUD.create_book(db_session, BookCreate(title="Very Long Title With Many Words", description="Long title"))
        
        stats = BookCRUD.get_books_statistics(db_session)
        
        assert stats["total_books"] == 3
        assert stats["average_title_length"] > 0
        assert stats["oldest_book_date"] is not None
        assert stats["newest_book_date"] is not None
    
    def test_create_book_with_transaction_auto_description(self, db_session: Session):
        """Test creating book with transaction and auto-description."""
        book_data = BookCreate(title="Transaction Test")  # No description
        
        book = BookCRUD.create_book_with_transaction(db_session, book_data, auto_description=True)
        
        assert book.title == "Transaction Test"
        assert book.description == "This is a book titled 'Transaction Test'"
    
    def test_create_book_with_transaction_existing_description(self, db_session: Session):
        """Test creating book with transaction but existing description."""
        book_data = BookCreate(title="Transaction Test", description="Existing description")
        
        book = BookCRUD.create_book_with_transaction(db_session, book_data, auto_description=True)
        
        assert book.title == "Transaction Test"
        assert book.description == "Existing description"  # Should not be overridden
    
    def test_create_book_with_transaction_rollback_on_error(self, db_session: Session):
        """Test transaction rollback on error."""
        # Create initial book
        initial_book = BookCreate(title="Initial Book", description="Initial")
        BookCRUD.create_book(db_session, initial_book)
        
        # Try to create duplicate title
        duplicate_book = BookCreate(title="Initial Book", description="Duplicate")
        
        with pytest.raises(ValueError):
            BookCRUD.create_book_with_transaction(db_session, duplicate_book, auto_description=True)
        
        # Verify no additional books were created
        books, total = BookCRUD.get_books(db_session)
        assert total == 1
