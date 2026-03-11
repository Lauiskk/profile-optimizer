from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.database import get_db
from src.models.optimization import AnalysisRun
from src.models.profile import TargetRole

from src.config import settings
templates = Jinja2Templates(directory=settings.templates_dir)
router = APIRouter(prefix="/search")


@router.get("/", response_class=HTMLResponse)
async def search_page(
    request: Request,
    analysis_id: int | None = None,
    db: AsyncSession = Depends(get_db),
):
    searches = []
    target_role = None

    if analysis_id:
        analysis = await db.get(AnalysisRun, analysis_id)
        if analysis:
            target_role = await db.get(TargetRole, analysis.target_role_id)
            from src.services.boolean_search import generate_boolean_searches

            searches = await generate_boolean_searches(target_role)

    # Get recent analyses for dropdown
    analyses_result = await db.execute(
        select(AnalysisRun).order_by(AnalysisRun.created_at.desc()).limit(10)
    )
    analyses = analyses_result.scalars().all()

    return templates.TemplateResponse(
        "boolean_search.html",
        {
            "request": request,
            "searches": searches,
            "target_role": target_role,
            "analyses": analyses,
            "selected_analysis_id": analysis_id,
        },
    )


@router.post("/generate")
async def generate_searches(
    request: Request,
    analysis_id: int = Form(...),
    db: AsyncSession = Depends(get_db),
):
    analysis = await db.get(AnalysisRun, analysis_id)
    target_role = await db.get(TargetRole, analysis.target_role_id)

    from src.services.boolean_search import generate_boolean_searches

    searches = await generate_boolean_searches(target_role)

    return templates.TemplateResponse(
        "boolean_search.html",
        {
            "request": request,
            "searches": searches,
            "target_role": target_role,
            "analyses": [],
            "selected_analysis_id": analysis_id,
            "partial": True,
        },
    )
