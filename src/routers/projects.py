from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.database import get_db
from src.models.optimization import AnalysisRun
from src.models.profile import TargetRole, GitHubProfile

from src.config import settings
templates = Jinja2Templates(directory=settings.templates_dir)
router = APIRouter(prefix="/projects")


@router.get("/", response_class=HTMLResponse)
async def projects_page(
    request: Request,
    analysis_id: int | None = None,
    db: AsyncSession = Depends(get_db),
):
    suggestions = []
    target_role = None

    if analysis_id:
        analysis = await db.get(AnalysisRun, analysis_id)
        if analysis:
            target_role = await db.get(TargetRole, analysis.target_role_id)
            github_profile = (
                await db.get(GitHubProfile, analysis.github_profile_id)
                if analysis.github_profile_id
                else None
            )

            from src.services.project_advisor import suggest_projects

            suggestions = await suggest_projects(target_role, github_profile)

    # Get recent analyses for dropdown
    analyses_result = await db.execute(
        select(AnalysisRun).order_by(AnalysisRun.created_at.desc()).limit(10)
    )
    analyses = analyses_result.scalars().all()

    return templates.TemplateResponse(
        "projects.html",
        {
            "request": request,
            "suggestions": suggestions,
            "target_role": target_role,
            "analyses": analyses,
            "selected_analysis_id": analysis_id,
        },
    )
