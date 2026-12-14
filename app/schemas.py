from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class NoteIn(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    body: str = Field(default="", max_length=8000)

    @field_validator("title")
    @classmethod
    def strip_title(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("title must not be blank")
        return cleaned


class NoteOut(BaseModel):
    id: int
    title: str
    body: str
    updated_at: str
