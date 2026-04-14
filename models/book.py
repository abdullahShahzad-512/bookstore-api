from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import date, datetime
from bson import ObjectId


# ── Helpers ──────────────────────────────────────────────────────────────────

def serialize_doc(doc: dict) -> dict:
    """Convert MongoDB document to JSON-serialisable dict."""
    if doc is None:
        return None
    doc["id"] = str(doc.pop("_id"))
    return doc


# ── Schemas ───────────────────────────────────────────────────────────────────

class BookCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, examples=["The Alchemist"])
    author: str = Field(..., min_length=1, max_length=100, examples=["Paulo Coelho"])
    price: float = Field(..., gt=0, examples=[15.99])
    isbn: str = Field(..., min_length=10, max_length=13, examples=["9780062315007"])
    published_date: date = Field(..., examples=["1988-05-01"])

    @field_validator("isbn")
    @classmethod
    def isbn_must_be_numeric(cls, v: str) -> str:
        cleaned = v.replace("-", "").replace(" ", "")
        if not cleaned.isdigit():
            raise ValueError("ISBN must contain only digits (hyphens allowed)")
        return cleaned

    def to_mongo(self) -> dict:
        data = self.model_dump()
        # Store date as datetime for MongoDB compatibility
        data["published_date"] = datetime.combine(data["published_date"], datetime.min.time())
        return data


class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    author: Optional[str] = Field(None, min_length=1, max_length=100)
    price: Optional[float] = Field(None, gt=0)
    isbn: Optional[str] = Field(None, min_length=10, max_length=13)
    published_date: Optional[date] = None

    @field_validator("isbn")
    @classmethod
    def isbn_must_be_numeric(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        cleaned = v.replace("-", "").replace(" ", "")
        if not cleaned.isdigit():
            raise ValueError("ISBN must contain only digits (hyphens allowed)")
        return cleaned

    def to_mongo(self) -> dict:
        data = {k: v for k, v in self.model_dump().items() if v is not None}
        if "published_date" in data:
            data["published_date"] = datetime.combine(data["published_date"], datetime.min.time())
        return data


class BookResponse(BaseModel):
    id: str
    title: str
    author: str
    price: float
    isbn: str
    published_date: datetime

    class Config:
        from_attributes = True
