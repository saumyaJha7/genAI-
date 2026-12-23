from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Details(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: Literal["resume", "jd"]
    skills: list[str]
    experience: str
    projects: list[str]


class MatchScore(BaseModel):
    score: int = Field(strict=True, ge=0, le=100)
