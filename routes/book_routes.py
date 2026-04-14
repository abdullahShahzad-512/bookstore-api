from fastapi import APIRouter, Query, status
from typing import Optional

from models.book import BookCreate, BookUpdate, BookResponse
from controllers.book_controller import (
    create_book,
    get_all_books,
    get_book_by_id,
    update_book,
    delete_book,
)

router = APIRouter(prefix="/books", tags=["Books"])


@router.post(
    "/",
    response_model=BookResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a new book",
)
async def add_book(book: BookCreate):
    """Create a new book record in the database."""
    return await create_book(book)


@router.get(
    "/",
    response_model=list[BookResponse],
    summary="Get all books",
)
async def list_books(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Max records to return"),
    search: Optional[str] = Query(None, description="Search by title or author"),
):
    """Retrieve all books with optional pagination and search."""
    return await get_all_books(skip=skip, limit=limit, search=search)


@router.get(
    "/{book_id}",
    response_model=BookResponse,
    summary="Get a single book by ID",
)
async def get_book(book_id: str):
    """Fetch one book using its MongoDB ObjectId."""
    return await get_book_by_id(book_id)


@router.put(
    "/{book_id}",
    response_model=BookResponse,
    summary="Update a book",
)
async def edit_book(book_id: str, book: BookUpdate):
    """Update one or more fields of an existing book."""
    return await update_book(book_id, book)


@router.delete(
    "/{book_id}",
    summary="Delete a book",
    status_code=status.HTTP_200_OK,
)
async def remove_book(book_id: str):
    """Permanently delete a book from the database."""
    return await delete_book(book_id)
