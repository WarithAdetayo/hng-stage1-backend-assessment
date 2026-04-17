import uuid
import asyncio
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import JSONResponse

from app.database import get_db
from app.schemas import ProfileCreate, ProfileFull, ProfileSummary
from app.external import fetch_genderize, fetch_agify, fetch_nationalize, classify_age_group

router = APIRouter()


def uuid7() -> str:
    """Generate a UUID v7 (time-ordered)."""
    import time
    ts_ms = int(time.time() * 1000)
    rand = uuid.uuid4().int & ((1 << 74) - 1)
    val = (ts_ms << 80) | (0x7 << 76) | rand
    hex_str = f"{val:032x}"
    return f"{hex_str[:8]}-{hex_str[8:12]}-{hex_str[12:16]}-{hex_str[16:20]}-{hex_str[20:32]}"


def row_to_full(row) -> dict:
    return {
        "id": row["id"],
        "name": row["name"],
        "gender": row["gender"],
        "gender_probability": row["gender_probability"],
        "sample_size": row["sample_size"],
        "age": row["age"],
        "age_group": row["age_group"],
        "country_id": row["country_id"],
        "country_probability": row["country_probability"],
        "created_at": row["created_at"],
    }


def row_to_summary(row) -> dict:
    return {
        "id": row["id"],
        "name": row["name"],
        "gender": row["gender"],
        "age": row["age"],
        "age_group": row["age_group"],
        "country_id": row["country_id"],
    }


@router.post("/profiles", status_code=201)
async def create_profile(body: ProfileCreate, db=Depends(get_db)):
    name = body.name.strip() if body.name else ""

    if not name:
        raise HTTPException(status_code=400, detail={"status": "error", "message": "name is required"})

    # Idempotency check
    async with db.execute("SELECT * FROM profiles WHERE LOWER(name) = LOWER(?)", (name,)) as cursor:
        existing = await cursor.fetchone()

    if existing:
        return JSONResponse(
            status_code=200,
            content={
                "status": "success",
                "message": "Profile already exists",
                "data": row_to_full(existing),
            },
        )

    # Fetch all three APIs concurrently
    gender_data, age_data, nation_data = await asyncio.gather(
        fetch_genderize(name),
        fetch_agify(name),
        fetch_nationalize(name),
    )

    age = age_data["age"]
    profile = {
        "id": uuid7(),
        "name": name,
        "gender": gender_data["gender"],
        "gender_probability": gender_data["gender_probability"],
        "sample_size": gender_data["sample_size"],
        "age": age,
        "age_group": classify_age_group(age),
        "country_id": nation_data["country_id"],
        "country_probability": nation_data["country_probability"],
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    await db.execute(
        """INSERT INTO profiles
           (id, name, gender, gender_probability, sample_size, age, age_group, country_id, country_probability, created_at)
           VALUES (:id, :name, :gender, :gender_probability, :sample_size, :age, :age_group, :country_id, :country_probability, :created_at)""",
        profile,
    )
    await db.commit()

    return JSONResponse(status_code=201, content={"status": "success", "data": profile})


@router.get("/profiles/{id}")
async def get_profile(id: str, db=Depends(get_db)):
    async with db.execute("SELECT * FROM profiles WHERE id = ?", (id,)) as cursor:
        row = await cursor.fetchone()

    if not row:
        raise HTTPException(status_code=404, detail={"status": "error", "message": "Profile not found"})

    return {"status": "success", "data": row_to_full(row)}


@router.get("/profiles")
async def list_profiles(
    gender: Optional[str] = None,
    country_id: Optional[str] = None,
    age_group: Optional[str] = None,
    db=Depends(get_db),
):
    query = "SELECT * FROM profiles WHERE 1=1"
    params = []

    if gender:
        query += " AND LOWER(gender) = LOWER(?)"
        params.append(gender)
    if country_id:
        query += " AND LOWER(country_id) = LOWER(?)"
        params.append(country_id)
    if age_group:
        query += " AND LOWER(age_group) = LOWER(?)"
        params.append(age_group)

    async with db.execute(query, params) as cursor:
        rows = await cursor.fetchall()

    data = [row_to_summary(r) for r in rows]
    return {"status": "success", "count": len(data), "data": data}


@router.delete("/profiles/{id}", status_code=204)
async def delete_profile(id: str, db=Depends(get_db)):
    async with db.execute("SELECT id FROM profiles WHERE id = ?", (id,)) as cursor:
        row = await cursor.fetchone()

    if not row:
        raise HTTPException(status_code=404, detail={"status": "error", "message": "Profile not found"})

    await db.execute("DELETE FROM profiles WHERE id = ?", (id,))
    await db.commit()
    return Response(status_code=204)
