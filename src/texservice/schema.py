from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class ContactItem(BaseModel):
    icon: str | None = None  # FontAwesome name (altacv) — ignored by moderncv
    text: str
    href: str | None = None


class Personal(BaseModel):
    first_name: str
    last_name: str
    tagline: str | None = None
    photo: str | None = None  # filename of a photo bundled in the request, or None
    contacts: list[ContactItem] = Field(default_factory=list)


class DatedEntry(BaseModel):
    start: str | None = None
    end: str | None = None  # use "present" for current
    title: str
    organization: str | None = None
    location: str | None = None
    description: str | None = None
    bullets: list[str] = Field(default_factory=list)


class Skill(BaseModel):
    name: str
    level: int | None = None  # 1-5 (altacv \cvskill); moderncv shows level as text


class TaggedSkill(BaseModel):
    name: str


class Publication(BaseModel):
    authors: str
    title: str
    venue: str | None = None
    year: int | None = None
    url: str | None = None


class CVData(BaseModel):
    personal: Personal
    summary: str | None = None
    experience: list[DatedEntry] = Field(default_factory=list)
    education: list[DatedEntry] = Field(default_factory=list)
    projects: list[DatedEntry] = Field(default_factory=list)
    skills: list[Skill] = Field(default_factory=list)
    tags: list[TaggedSkill] = Field(default_factory=list)  # short tag-style skills
    languages: list[Skill] = Field(default_factory=list)
    publications: list[Publication] = Field(default_factory=list)


class RenderRequest(BaseModel):
    template: Literal["altacv", "moderncv"]
    data: CVData
    engine: Literal["pdflatex", "xelatex", "lualatex"] = "xelatex"
