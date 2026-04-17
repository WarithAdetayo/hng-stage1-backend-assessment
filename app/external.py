import httpx
from fastapi import HTTPException


async def fetch_genderize(name: str) -> dict:
    async with httpx.AsyncClient(timeout=10) as client:
        try:
            r = await client.get(f"https://api.genderize.io?name={name}")
            r.raise_for_status()
            data = r.json()
        except Exception:
            raise HTTPException(status_code=502, detail={"status": "502", "message": "Genderize returned an invalid response"})

    if not data.get("gender") or not data.get("count"):
        raise HTTPException(status_code=502, detail={"status": "502", "message": "Genderize returned an invalid response"})

    return {
        "gender": data["gender"],
        "gender_probability": data["probability"],
        "sample_size": data["count"],
    }


async def fetch_agify(name: str) -> dict:
    async with httpx.AsyncClient(timeout=10) as client:
        try:
            r = await client.get(f"https://api.agify.io?name={name}")
            r.raise_for_status()
            data = r.json()
        except Exception:
            raise HTTPException(status_code=502, detail={"status": "502", "message": "Agify returned an invalid response"})

    if data.get("age") is None:
        raise HTTPException(status_code=502, detail={"status": "502", "message": "Agify returned an invalid response"})

    return {"age": data["age"]}


async def fetch_nationalize(name: str) -> dict:
    async with httpx.AsyncClient(timeout=10) as client:
        try:
            r = await client.get(f"https://api.nationalize.io?name={name}")
            r.raise_for_status()
            data = r.json()
        except Exception:
            raise HTTPException(status_code=502, detail={"status": "502", "message": "Nationalize returned an invalid response"})

    countries = data.get("country") or []
    if not countries:
        raise HTTPException(status_code=502, detail={"status": "502", "message": "Nationalize returned an invalid response"})

    top = max(countries, key=lambda c: c["probability"])
    return {
        "country_id": top["country_id"],
        "country_probability": top["probability"],
    }


def classify_age_group(age: int) -> str:
    if age <= 12:
        return "child"
    elif age <= 19:
        return "teenager"
    elif age <= 59:
        return "adult"
    else:
        return "senior"
