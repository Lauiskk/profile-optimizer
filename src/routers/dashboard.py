from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import settings
from src.models.database import get_db
from src.models.optimization import AnalysisRun, Suggestion

templates = Jinja2Templates(directory=settings.templates_dir)
router = APIRouter()


@router.get("/", response_class=HTMLResponse)
async def dashboard(request: Request, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(AnalysisRun).order_by(AnalysisRun.created_at.desc()).limit(5)
    )
    recent_analyses = result.scalars().all()

    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "recent_analyses": recent_analyses},
    )


@router.post("/analysis/{analysis_id}/delete")
async def delete_analysis(
    analysis_id: int,
    db: AsyncSession = Depends(get_db),
):
    await db.execute(
        delete(Suggestion).where(Suggestion.analysis_run_id == analysis_id)
    )
    await db.execute(
        delete(AnalysisRun).where(AnalysisRun.id == analysis_id)
    )
    await db.commit()
    return RedirectResponse(url="/", status_code=303)
