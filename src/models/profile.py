from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.models.database import Base


class TargetRole(Base):
    __tablename__ = "target_roles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    seniority: Mapped[str] = mapped_column(String(50))
    target_companies: Mapped[dict] = mapped_column(JSON, default=list)
    target_locations: Mapped[dict] = mapped_column(JSON, default=list)
    key_skills: Mapped[dict] = mapped_column(JSON, default=list)
    salary_range_min: Mapped[int | None] = mapped_column(Integer, nullable=True)
    salary_range_max: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class LinkedInProfile(Base):
    __tablename__ = "linkedin_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(200))
    headline: Mapped[str] = mapped_column(String(500), default="")
    summary: Mapped[str] = mapped_column(Text, default="")
    location: Mapped[str] = mapped_column(String(200), default="")
    experiences: Mapped[dict] = mapped_column(JSON, default=list)
    education: Mapped[dict] = mapped_column(JSON, default=list)
    skills: Mapped[dict] = mapped_column(JSON, default=list)
    certifications: Mapped[dict] = mapped_column(JSON, default=list)
    languages: Mapped[dict] = mapped_column(JSON, default=list)
    recommendations_count: Mapped[int] = mapped_column(Integer, default=0)
    connections_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    raw_import_data: Mapped[dict] = mapped_column(JSON, default=dict)
    imported_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class GitHubProfile(Base):
    __tablename__ = "github_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(100))
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    readme_content: Mapped[str | None] = mapped_column(Text, nullable=True)
    public_repos_count: Mapped[int] = mapped_column(Integer, default=0)
    followers: Mapped[int] = mapped_column(Integer, default=0)
    following: Mapped[int] = mapped_column(Integer, default=0)
    top_languages: Mapped[dict] = mapped_column(JSON, default=dict)
    pinned_repos: Mapped[dict] = mapped_column(JSON, default=list)
    contribution_stats: Mapped[dict] = mapped_column(JSON, default=dict)
    notable_repos: Mapped[dict] = mapped_column(JSON, default=list)
    heuristic_score: Mapped[float] = mapped_column(Float, default=0.0)
    fetched_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
