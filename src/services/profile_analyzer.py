from sqlalchemy.ext.asyncio import AsyncSession

from src.config import settings
from src.models.optimization import AnalysisRun
from src.models.profile import GitHubProfile, LinkedInProfile, TargetRole
from src.services import ai_client


async def run_analysis(
    db: AsyncSession,
    target_role: TargetRole,
    linkedin_profile: LinkedInProfile | None,
    github_profile: GitHubProfile | None,
) -> AnalysisRun:
    linkedin_score = None
    github_score = None
    weaknesses = []
    strengths = []

    # Heuristic + AI analysis for LinkedIn
    if linkedin_profile:
        li_heuristic = _linkedin_heuristic_score(linkedin_profile)
        li_ai_result = await _ai_analyze_linkedin(linkedin_profile, target_role)
        linkedin_score = (li_heuristic + li_ai_result["score"]) / 2
        weaknesses.extend(li_ai_result.get("weaknesses", []))
        strengths.extend(li_ai_result.get("strengths", []))

    # Heuristic + AI analysis for GitHub
    if github_profile:
        gh_heuristic = github_profile.heuristic_score
        gh_ai_result = await _ai_analyze_github(github_profile, target_role)
        github_score = (gh_heuristic + gh_ai_result["score"]) / 2
        weaknesses.extend(gh_ai_result.get("weaknesses", []))
        strengths.extend(gh_ai_result.get("strengths", []))

    # Calculate overall score
    scores = [s for s in [linkedin_score, github_score] if s is not None]
    overall_score = sum(scores) / len(scores) if scores else 0

    analysis = AnalysisRun(
        target_role_id=target_role.id,
        linkedin_profile_id=linkedin_profile.id if linkedin_profile else None,
        github_profile_id=github_profile.id if github_profile else None,
        overall_score=overall_score,
        linkedin_score=linkedin_score,
        github_score=github_score,
        weaknesses=weaknesses,
        strengths=strengths,
        ai_model_used=settings.ai_model,
    )
    db.add(analysis)
    await db.commit()
    await db.refresh(analysis)
    return analysis


def _linkedin_heuristic_score(profile: LinkedInProfile) -> float:
    score = 0.0

    # Headline quality (0-20)
    if profile.headline:
        if len(profile.headline) >= 30:
            score += 20
        elif len(profile.headline) >= 10:
            score += 10
        else:
            score += 5

    # Summary quality (0-25)
    if profile.summary:
        if len(profile.summary) >= 300:
            score += 25
        elif len(profile.summary) >= 100:
            score += 15
        else:
            score += 5

    # Experience entries (0-20)
    exp_count = len(profile.experiences) if isinstance(profile.experiences, list) else 0
    if exp_count >= 3:
        score += 20
    elif exp_count >= 1:
        score += 10

    # Skills (0-15)
    skill_count = len(profile.skills) if isinstance(profile.skills, list) else 0
    if skill_count >= 10:
        score += 15
    elif skill_count >= 5:
        score += 10
    elif skill_count >= 1:
        score += 5

    # Education (0-10)
    if profile.education:
        score += 10

    # Completeness bonus (0-10)
    if profile.location:
        score += 5
    if profile.certifications:
        score += 5

    return min(score, 100.0)


async def _ai_analyze_linkedin(
    profile: LinkedInProfile, target_role: TargetRole
) -> dict:
    try:
        result = await ai_client.generate_json(
            "analyze_linkedin.j2",
            {
                "profile": {
                    "full_name": profile.full_name,
                    "headline": profile.headline,
                    "summary": profile.summary,
                    "location": profile.location,
                    "experiences": profile.experiences,
                    "education": profile.education,
                    "skills": profile.skills,
                    "certifications": profile.certifications,
                },
                "target_role": {
                    "title": target_role.title,
                    "seniority": target_role.seniority,
                    "key_skills": target_role.key_skills,
                    "target_locations": target_role.target_locations,
                },
            },
        )
        return result
    except Exception:
        return {"score": 50, "weaknesses": [], "strengths": []}


async def _ai_analyze_github(
    profile: GitHubProfile, target_role: TargetRole
) -> dict:
    try:
        result = await ai_client.generate_json(
            "analyze_github.j2",
            {
                "profile": {
                    "username": profile.username,
                    "bio": profile.bio,
                    "readme_content": profile.readme_content,
                    "public_repos_count": profile.public_repos_count,
                    "followers": profile.followers,
                    "top_languages": profile.top_languages,
                    "pinned_repos": profile.pinned_repos,
                    "notable_repos": profile.notable_repos,
                    "contribution_stats": profile.contribution_stats,
                },
                "target_role": {
                    "title": target_role.title,
                    "seniority": target_role.seniority,
                    "key_skills": target_role.key_skills,
                },
            },
        )
        return result
    except Exception:
        return {"score": profile.heuristic_score, "weaknesses": [], "strengths": []}
