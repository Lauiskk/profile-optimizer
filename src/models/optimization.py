from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column

from src.models.database import Base


class AnalysisRun(Base):
    __tablename__ = "analysis_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    target_role_id: Mapped[int] = mapped_column(ForeignKey("target_roles.id"))
    linkedin_profile_id: Mapped[int | None] = mapped_column(
        ForeignKey("linkedin_profiles.id"), nullable=True
    )
    github_profile_id: Mapped[int | None] = mapped_column(
        ForeignKey("github_profiles.id"), nullable=True
    )
    overall_score: Mapped[float] = mapped_column(Float, default=0.0)
    linkedin_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    github_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    weaknesses: Mapped[dict] = mapped_column(JSON, default=list)
    strengths: Mapped[dict] = mapped_column(JSON, default=list)
    ai_model_used: Mapped[str] = mapped_column(String(100), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Suggestion(Base):
    __tablename__ = "suggestions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    analysis_run_id: Mapped[int] = mapped_column(ForeignKey("analysis_runs.id"))
    category: Mapped[str] = mapped_column(String(50))
    section_label: Mapped[str] = mapped_column(String(200))
    original_text: Mapped[str] = mapped_column(Text, default="")
    suggested_text: Mapped[str] = mapped_column(Text, default="")
    reasoning: Mapped[str] = mapped_column(Text, default="")
    impact_score: Mapped[int] = mapped_column(Integer, default=3)
    status: Mapped[str] = mapped_column(String(20), default="pending")
    user_final_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
