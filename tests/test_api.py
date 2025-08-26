"""Integration tests for FastAPI endpoints."""

import pytest
from fastapi.testclient import TestClient


class TestBookAPI:
    """Test class for Book API endpoints."""
    
    def test_root_endpoint(self, client: TestClient):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "FastAPI CRUD Service"
        assert "endpoints" in data
    
    def test_health_check_endpoint(self, client: TestClient):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "FastAPI CRUD Service"
    
    def test_create_book_success(self, client: TestClient, sample_book_data):
        """Test successful book creation via API."""
        response = client.post("/items/", json=sample_book_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["title"] == sample_book_data["title"]
        assert data["description"] == sample_book_data["description"]
        assert "id" in data
        assert "created_at" in data
    
    def test_create_book_with_auto_description(self, client: TestClient):
        """Test creating book with auto-generated description."""
        book_data = {"title": "Auto Description Book"}
        response = client.post("/items/?auto_description=true", json=book_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["title"] == "Auto Description Book"
        assert data["description"] == "This is a book titled 'Auto Description Book'"
    
    def test_create_book_validation_error(self, client: TestClient):
        """Test book creation with validation error."""
        invalid_data = {"title": ""}  # Empty title should fail validation
        response = client.post("/items/", json=invalid_data)
        assert response.status_code == 422  # Validation error
    
    def test_create_book_duplicate_title(self, client: TestClient, sample_book_data):
        """Test creating book with duplicate title."""
        # Create first book
        client.post("/items/", json=sample_book_data)
        
        # Try to create second book with same title
        response = client.post("/items/", json=sample_book_data)
        assert response.status_code == 400
        
        data = response.json()
        assert "already exists" in data["detail"]
    
    def test_get_books_empty(self, client: TestClient):
        """Test getting books when none exist."""
        response = client.get("/items/")
        assert response.status_code == 200
        
        data = response.json()
        assert data["books"] == []
        assert data["total"] == 0
        assert data["page"] == 1
        assert data["per_page"] == 10
        assert data["total_pages"] == 1
    
    def test_get_books_with_data(self, client: TestClient):
        """Test getting books when data exists."""
        # Create test books
        books_data = [
            {"title": "Book 1", "description": "First book"},
            {"title": "Book 2", "description": "Second book"},
            {"title": "Book 3", "description": "Third book"}
        ]
        
        for book_data in books_data:
            client.post("/items/", json=book_data)
        
        response = client.get("/items/")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["books"]) == 3
        assert data["total"] == 3
        assert data["page"] == 1
        assert data["per_page"] == 10
        assert data["total_pages"] == 1
    
    def test_get_books_pagination(self, client: TestClient):
        """Test books pagination."""
        # Create 5 test books
        for i in range(5):
            book_data = {"title": f"Book {i}", "description": f"Description {i}"}
            client.post("/items/", json=book_data)
        
        # Test first page
        response = client.get("/items/?page=1&per_page=2")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["books"]) == 2
        assert data["total"] == 5
        assert data["page"] == 1
        assert data["per_page"] == 2
        assert data["total_pages"] == 3
        
        # Test second page
        response = client.get("/items/?page=2&per_page=2")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["books"]) == 2
        assert data["page"] == 2
    
    def test_get_books_search(self, client: TestClient):
        """Test books search functionality."""
        # Create test books
        books_data = [
            {"title": "Python Programming", "description": "Learn Python basics"},
            {"title": "Java Fundamentals", "description": "Introduction to Java"},
            {"title": "Web Development", "description": "Python web frameworks"}
        ]
        
        for book_data in books_data:
            client.post("/items/", json=book_data)
        
        # Search by title
        response = client.get("/items/?search=Python")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] == 2  # "Python Programming" and "Web Development"
        
        # Search by description
        response = client.get("/items/?search=Java")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] == 1
        assert data["books"][0]["title"] == "Java Fundamentals"
    
    def test_get_book_by_id_success(self, client: TestClient, sample_book_data):
        """Test getting a specific book by ID."""
        # Create a book
        create_response = client.post("/items/", json=sample_book_data)
        created_book = create_response.json()
        book_id = created_book["id"]
        
        # Get the book
        response = client.get(f"/items/{book_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == book_id
        assert data["title"] == sample_book_data["title"]
        assert data["description"] == sample_book_data["description"]
    
    def test_get_book_by_id_not_found(self, client: TestClient):
        """Test getting a non-existent book by ID."""
        response = client.get("/items/999")
        assert response.status_code == 404
        
        data = response.json()
        assert "not found" in data["detail"]
    
    def test_update_book_put_success(self, client: TestClient, sample_book_data, sample_book_update_data):
        """Test successful book update via PUT."""
        # Create a book
        create_response = client.post("/items/", json=sample_book_data)
        created_book = create_response.json()
        book_id = created_book["id"]
        
        # Update the book
        response = client.put(f"/items/{book_id}", json=sample_book_update_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == book_id
        assert data["title"] == sample_book_update_data["title"]
        assert data["description"] == sample_book_update_data["description"]
    
    def test_update_book_patch_success(self, client: TestClient, sample_book_data):
        """Test successful book update via PATCH."""
        # Create a book
        create_response = client.post("/items/", json=sample_book_data)
        created_book = create_response.json()
        book_id = created_book["id"]
        
        # Partial update
        update_data = {"title": "Partially Updated Title"}
        response = client.patch(f"/items/{book_id}", json=update_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == book_id
        assert data["title"] == "Partially Updated Title"
        assert data["description"] == sample_book_data["description"]  # Unchanged
    
    def test_update_book_not_found(self, client: TestClient, sample_book_update_data):
        """Test updating a non-existent book."""
        response = client.put("/items/999", json=sample_book_update_data)
        assert response.status_code == 404
        
        data = response.json()
        assert "not found" in data["detail"]
    
    def test_update_book_duplicate_title(self, client: TestClient):
        """Test updating book to duplicate title."""
        # Create two books
        book1_data = {"title": "Book One", "description": "First book"}
        book2_data = {"title": "Book Two", "description": "Second book"}
        
        create_response1 = client.post("/items/", json=book1_data)
        create_response2 = client.post("/items/", json=book2_data)
        
        book2_id = create_response2.json()["id"]
        
        # Try to update book2 title to book1's title
        update_data = {"title": "Book One"}
        response = client.put(f"/items/{book2_id}", json=update_data)
        assert response.status_code == 400
        
        data = response.json()
        assert "already exists" in data["detail"]
    
    def test_delete_book_success(self, client: TestClient, sample_book_data):
        """Test successful book deletion."""
        # Create a book
        create_response = client.post("/items/", json=sample_book_data)
        created_book = create_response.json()
        book_id = created_book["id"]
        
        # Delete the book
        response = client.delete(f"/items/{book_id}")
        assert response.status_code == 204
        
        # Verify book is deleted
        get_response = client.get(f"/items/{book_id}")
        assert get_response.status_code == 404
    
    def test_delete_book_not_found(self, client: TestClient):
        """Test deleting a non-existent book."""
        response = client.delete("/items/999")
        assert response.status_code == 404
        
        data = response.json()
        assert "not found" in data["detail"]
    
    def test_get_books_statistics(self, client: TestClient):
        """Test getting books statistics endpoint."""
        # Create test books
        books_data = [
            {"title": "Short", "description": "Short title"},
            {"title": "Medium Length", "description": "Medium title"},
            {"title": "Very Long Title", "description": "Long title"}
        ]
        
        for book_data in books_data:
            client.post("/items/", json=book_data)
        
        response = client.get("/items/stats/summary")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total_books"] == 3
        assert data["average_title_length"] > 0
        assert "oldest_book_date" in data
        assert "newest_book_date" in data
    
    def test_api_documentation_endpoints(self, client: TestClient):
        """Test that API documentation endpoints are accessible."""
        # Test OpenAPI schema
        response = client.get("/openapi.json")
        assert response.status_code == 200
        
        # Test Swagger UI (docs)
        response = client.get("/docs")
        assert response.status_code == 200
        
        # Test ReDoc
        response = client.get("/redoc")
        assert response.status_code == 200
