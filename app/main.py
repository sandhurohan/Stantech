from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from app.database import create_tables
from app.routers import books


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    create_tables()
    yield
    # Shutdown
    pass


app = FastAPI(
    title="FastAPI CRUD Service",
    description="A FastAPI application that exposes CRUD operations for Book resources",
    version="1.0.0",
    lifespan=lifespan
)


@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": str(exc)}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions globally."""
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


# Include routers
app.include_router(books.router)


@app.get("/", tags=["root"])
async def root():
    return {
        "message": "FastAPI CRUD Service",
        "version": "1.0.0",
        "description": "CRUD operations for Book resources",
        "endpoints": {
            "docs": "/docs",
            "redoc": "/redoc",
            "books": "/items"
        }
    }


@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "FastAPI CRUD Service"}
