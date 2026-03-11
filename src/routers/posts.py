from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.database import get_db
from src.models.optimization import AnalysisRun
from src.models.post import GeneratedPost
from src.models.profile import TargetRole, LinkedInProfile, GitHubProfile

from src.config import settings
templates = Jinja2Templates(directory=settings.templates_dir)
router = APIRouter(prefix="/posts")


@router.get("/", response_class=HTMLResponse)
async def posts_page(
    request: Request,
    analysis_id: int | None = None,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(GeneratedPost).order_by(GeneratedPost.created_at.desc()).limit(20)
    )
    posts = result.scalars().all()

    # Get recent analyses for the dropdown
    analyses_result = await db.execute(
        select(AnalysisRun).order_by(AnalysisRun.created_at.desc()).limit(10)
    )
    analyses = analyses_result.scalars().all()

    return templates.TemplateResponse(
        "posts.html",
        {
            "request": request,
            "posts": posts,
            "analyses": analyses,
            "selected_analysis_id": analysis_id,
        },
    )


@router.post("/generate")
async def generate_post(
    request: Request,
    category: str = Form(...),
    analysis_id: int = Form(...),
    db: AsyncSession = Depends(get_db),
):
    from src.services.post_generator import generate_linkedin_post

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

    post = await generate_linkedin_post(
        db=db,
        category=category,
        analysis=analysis,
        target_role=target_role,
        linkedin_profile=linkedin_profile,
        github_profile=github_profile,
    )

    return templates.TemplateResponse(
        "components/post_card.html",
        {"request": request, "post": post},
    )
