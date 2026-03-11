from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.models.database import get_db
from src.models.optimization import AnalysisRun, Suggestion
from src.models.profile import TargetRole, LinkedInProfile, GitHubProfile

from src.config import settings
templates = Jinja2Templates(directory=settings.templates_dir)
router = APIRouter(prefix="/optimize")


@router.get("/{analysis_id}", response_class=HTMLResponse)
async def generate_optimizations(
    request: Request,
    analysis_id: int,
    db: AsyncSession = Depends(get_db),
):
    analysis = await db.get(AnalysisRun, analysis_id)
    target_role = await db.get(TargetRole, analysis.target_role_id)

    # Check if suggestions already exist
    result = await db.execute(
        select(Suggestion).where(Suggestion.analysis_run_id == analysis_id)
    )
    suggestions = result.scalars().all()

    if not suggestions:
        from src.services.optimizer import generate_suggestions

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

        suggestions = await generate_suggestions(
            db=db,
            analysis=analysis,
            target_role=target_role,
            linkedin_profile=linkedin_profile,
            github_profile=github_profile,
        )

    return templates.TemplateResponse(
        "before_after.html",
        {
            "request": request,
            "analysis": analysis,
            "suggestions": suggestions,
            "target_role": target_role,
        },
    )


@router.post("/suggestion/{suggestion_id}/accept")
async def accept_suggestion(
    suggestion_id: int,
    db: AsyncSession = Depends(get_db),
):
    suggestion = await db.get(Suggestion, suggestion_id)
    suggestion.status = "accepted"
    suggestion.user_final_text = suggestion.suggested_text
    await db.commit()
    return {"status": "accepted"}


@router.post("/suggestion/{suggestion_id}/reject")
async def reject_suggestion(
    suggestion_id: int,
    db: AsyncSession = Depends(get_db),
):
    suggestion = await db.get(Suggestion, suggestion_id)
    suggestion.status = "rejected"
    await db.commit()
    return {"status": "rejected"}
