from pydantic import BaseModel
from typing import Optional


class ProfileCreate(BaseModel):
    name: str


class ProfileFull(BaseModel):
    id: str
    name: str
    gender: Optional[str]
    gender_probability: Optional[float]
    sample_size: Optional[int]
    age: Optional[int]
    age_group: Optional[str]
    country_id: Optional[str]
    country_probability: Optional[float]
    created_at: str


class ProfileSummary(BaseModel):
    id: str
    name: str
    gender: Optional[str]
    age: Optional[int]
    age_group: Optional[str]
    country_id: Optional[str]
