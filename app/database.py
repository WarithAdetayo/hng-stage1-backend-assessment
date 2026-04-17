import aiosqlite
import os

DB_PATH = os.getenv("DB_PATH", "profiles.db")


async def get_db():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        yield db


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS profiles (
                id TEXT PRIMARY KEY,
                name TEXT UNIQUE NOT NULL,
                gender TEXT,
                gender_probability REAL,
                sample_size INTEGER,
                age INTEGER,
                age_group TEXT,
                country_id TEXT,
                country_probability REAL,
                created_at TEXT NOT NULL
            )
        """)
        await db.commit()
