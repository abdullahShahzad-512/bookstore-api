from motor.motor_asyncio import AsyncIOMotorClient
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    mongodb_url: str = "mongodb://localhost:27017"
    database_name: str = "bookstore_db"

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()


class Database:
    client: AsyncIOMotorClient = None


db = Database()


async def connect_db():
    settings = get_settings()
    db.client = AsyncIOMotorClient(settings.mongodb_url)
    print(f"✅ Connected to MongoDB at {settings.mongodb_url}")


async def close_db():
    if db.client:
        db.client.close()
        print("🔌 MongoDB connection closed")


def get_database():
    settings = get_settings()
    return db.client[settings.database_name]
