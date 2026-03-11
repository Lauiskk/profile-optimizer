from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.database import get_db
from src.models.calendar import ContentCalendar
from src.models.optimization import AnalysisRun
from src.models.profile import TargetRole, LinkedInProfile, GitHubProfile

from src.config import settings
templates = Jinja2Templates(directory=settings.templates_dir)
router = APIRouter(prefix="/calendar")


@router.get("/", response_class=HTMLResponse)
async def calendar_page(
    request: Request,
    analysis_id: int | None = None,
    db: AsyncSession = Depends(get_db),
):
    calendar = None

    if analysis_id:
        result = await db.execute(
            select(ContentCalendar)
            .where(ContentCalendar.target_role_id == analysis_id)
            .order_by(ContentCalendar.created_at.desc())
            .limit(1)
        )
        calendar = result.scalar_one_or_none()

    # Get recent analyses for dropdown
    analyses_result = await db.execute(
        select(AnalysisRun).order_by(AnalysisRun.created_at.desc()).limit(10)
    )
    analyses = analyses_result.scalars().all()

    return templates.TemplateResponse(
        "calendar.html",
        {
            "request": request,
            "calendar": calendar,
            "analyses": analyses,
            "selected_analysis_id": analysis_id,
        },
    )


@router.post("/generate")
async def generate_calendar(
    request: Request,
    analysis_id: int = Form(...),
    weeks: int = Form(4),
    frequency: str = Form("3x_week"),
    db: AsyncSession = Depends(get_db),
):
    analysis = await db.get(AnalysisRun, analysis_id)
    target_role = await db.get(TargetRole, analysis.target_role_id)
    linkedin_profile = (
        await db.get(LinkedInProfile, analysis.linkedin_profile_id)
        if analysis.linkedin_profile_id
        else None
    )
    github_profile = (
        await db.get(GitHubProfile, analysis.github_profile_id)
        if analysis.github_profile_id
        else None
    )

    from src.services.calendar_generator import generate_content_calendar

    calendar = await generate_content_calendar(
        db=db,
        target_role=target_role,
        linkedin_profile=linkedin_profile,
        github_profile=github_profile,
        weeks=weeks,
        frequency=frequency,
    )

    return templates.TemplateResponse(
        "calendar.html",
        {
            "request": request,
            "calendar": calendar,
            "analyses": [],
            "selected_analysis_id": analysis_id,
        },
    )
