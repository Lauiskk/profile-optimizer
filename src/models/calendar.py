from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column

from src.models.database import Base


class ContentCalendar(Base):
    __tablename__ = "content_calendars"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    target_role_id: Mapped[int] = mapped_column(ForeignKey("target_roles.id"))
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)
    posting_frequency: Mapped[str] = mapped_column(String(20), default="3x_week")
    entries: Mapped[dict] = mapped_column(JSON, default=list)
    strategy_notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
