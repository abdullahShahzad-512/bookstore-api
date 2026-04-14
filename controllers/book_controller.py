from bson import ObjectId
from bson.errors import InvalidId
from fastapi import HTTPException, status
from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError

from core.database import get_database
from models.book import BookCreate, BookUpdate, serialize_doc


COLLECTION = "books"


def get_collection():
    return get_database()[COLLECTION]


async def ensure_isbn_index():
    """Create unique index on ISBN — call once at startup."""
    col = get_collection()
    await col.create_index([("isbn", ASCENDING)], unique=True)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _validate_object_id(book_id: str) -> ObjectId:
    try:
        return ObjectId(book_id)
    except (InvalidId, Exception):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"'{book_id}' is not a valid book ID."
        )


# ── CRUD ─────────────────────────────────────────────────────────────────────

async def create_book(data: BookCreate) -> dict:
    col = get_collection()
    try:
        result = await col.insert_one(data.to_mongo())
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A book with ISBN '{data.isbn}' already exists."
        )
    created = await col.find_one({"_id": result.inserted_id})
    return serialize_doc(created)


async def get_all_books(
    skip: int = 0,
    limit: int = 10,
    search: str | None = None,
) -> list[dict]:
    col = get_collection()
    query = {}
    if search:
        query = {
            "$or": [
                {"title": {"$regex": search, "$options": "i"}},
                {"author": {"$regex": search, "$options": "i"}},
            ]
        }
    cursor = col.find(query).skip(skip).limit(limit).sort("title", ASCENDING)
    books = await cursor.to_list(length=limit)
    return [serialize_doc(b) for b in books]


async def get_book_by_id(book_id: str) -> dict:
    col = get_collection()
    oid = _validate_object_id(book_id)
    book = await col.find_one({"_id": oid})
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with ID '{book_id}' not found."
        )
    return serialize_doc(book)


async def update_book(book_id: str, data: BookUpdate) -> dict:
    col = get_collection()
    oid = _validate_object_id(book_id)

    update_data = data.to_mongo()
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update."
        )

    try:
        result = await col.update_one({"_id": oid}, {"$set": update_data})
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A book with ISBN '{data.isbn}' already exists."
        )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with ID '{book_id}' not found."
        )

    updated = await col.find_one({"_id": oid})
    return serialize_doc(updated)


async def delete_book(book_id: str) -> dict:
    col = get_collection()
    oid = _validate_object_id(book_id)
    result = await col.delete_one({"_id": oid})
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with ID '{book_id}' not found."
        )
    return {"message": f"Book '{book_id}' deleted successfully."}
