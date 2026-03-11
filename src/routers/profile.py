from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.database import get_db
from src.models.profile import GitHubProfile, LinkedInProfile, TargetRole

from src.config import settings
templates = Jinja2Templates(directory=settings.templates_dir)
router = APIRouter(prefix="/profile")


@router.get("/new", response_class=HTMLResponse)
async def profile_input_form(request: Request):
    return templates.TemplateResponse("profile_input.html", {"request": request})


@router.get("/import")
async def import_redirect():
    return RedirectResponse(url="/profile/new", status_code=303)


@router.post("/import")
async def import_profile(
    request: Request,
    db: AsyncSession = Depends(get_db),
    target_title: str = Form(...),
    target_seniority: str = Form("senior"),
    target_skills: str = Form(""),
    target_locations: str = Form(""),
    target_companies: str = Form(""),
    github_username: str = Form(""),
    linkedin_name: str = Form(""),
    linkedin_headline: str = Form(""),
    linkedin_summary: str = Form(""),
    linkedin_location: str = Form(""),
    linkedin_skills: str = Form(""),
    linkedin_html: str = Form(""),
    linkedin_zip: UploadFile | None = File(None),
    linkedin_pdf: UploadFile | None = File(None),
):
    # Create target role
    target_role = TargetRole(
        title=target_title,
        seniority=target_seniority,
        key_skills=[s.strip() for s in target_skills.split(",") if s.strip()],
        target_locations=[l.strip() for l in target_locations.split(",") if l.strip()],
        target_companies=[c.strip() for c in target_companies.split(",") if c.strip()],
    )
    db.add(target_role)
    await db.flush()

    linkedin_profile_id = None
    github_profile_id = None

    # Handle LinkedIn data (priority: ZIP > PDF > HTML paste > manual)
    if linkedin_zip and linkedin_zip.filename:
        from src.services.linkedin_parser import parse_linkedin_zip

        zip_bytes = await linkedin_zip.read()
        linkedin_profile = await parse_linkedin_zip(zip_bytes)
        db.add(linkedin_profile)
        await db.flush()
        linkedin_profile_id = linkedin_profile.id
    elif linkedin_pdf and linkedin_pdf.filename:
        from src.services.linkedin_parser import parse_linkedin_pdf

        pdf_bytes = await linkedin_pdf.read()
        linkedin_profile = await parse_linkedin_pdf(pdf_bytes)
        db.add(linkedin_profile)
        await db.flush()
        linkedin_profile_id = linkedin_profile.id
    elif linkedin_html.strip():
        from src.services.linkedin_parser import parse_linkedin_html

        linkedin_profile = await parse_linkedin_html(linkedin_html)
        db.add(linkedin_profile)
        await db.flush()
        linkedin_profile_id = linkedin_profile.id
    elif linkedin_name:
        linkedin_profile = LinkedInProfile(
            full_name=linkedin_name,
            headline=linkedin_headline,
            summary=linkedin_summary,
            location=linkedin_location,
            skills=[s.strip() for s in linkedin_skills.split(",") if s.strip()],
        )
        db.add(linkedin_profile)
        await db.flush()
        linkedin_profile_id = linkedin_profile.id

    # Handle GitHub data
    if github_username:
        from src.services.github_analyzer import fetch_github_profile

        github_profile = await fetch_github_profile(github_username)
        db.add(github_profile)
        await db.flush()
        github_profile_id = github_profile.id

    await db.commit()

    return RedirectResponse(
        url=f"/profile/analyze?target_role_id={target_role.id}"
        f"&linkedin_id={linkedin_profile_id or ''}"
        f"&github_id={github_profile_id or ''}",
        status_code=303,
    )


@router.get("/analyze", response_class=HTMLResponse)
async def analyze_profile(
    request: Request,
    target_role_id: int,
    linkedin_id: str = "",
    github_id: str = "",
    db: AsyncSession = Depends(get_db),
):
    from src.services.profile_analyzer import run_analysis

    target_role = await db.get(TargetRole, target_role_id)
    linkedin_profile = await db.get(LinkedInProfile, int(linkedin_id)) if linkedin_id else None
    github_profile = await db.get(GitHubProfile, int(github_id)) if github_id else None

    analysis = await run_analysis(
        db=db,
        target_role=target_role,
        linkedin_profile=linkedin_profile,
        github_profile=github_profile,
    )

    return templates.TemplateResponse(
        "analysis.html",
        {
            "request": request,
            "analysis": analysis,
            "target_role": target_role,
            "linkedin_profile": linkedin_profile,
            "github_profile": github_profile,
        },
    )
