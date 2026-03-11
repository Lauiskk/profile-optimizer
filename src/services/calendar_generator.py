from datetime import date, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from src.models.calendar import ContentCalendar
from src.models.profile import GitHubProfile, LinkedInProfile, TargetRole
from src.services import ai_client


async def generate_content_calendar(
    db: AsyncSession,
    target_role: TargetRole,
    linkedin_profile: LinkedInProfile | None,
    github_profile: GitHubProfile | None,
    weeks: int = 4,
    frequency: str = "3x_week",
) -> ContentCalendar:
    context = {
        "target_role": {
            "title": target_role.title,
            "seniority": target_role.seniority,
            "key_skills": target_role.key_skills,
        },
        "weeks": weeks,
        "frequency": frequency,
        "linkedin": None,
        "github": None,
    }

    if linkedin_profile:
        context["linkedin"] = {
            "full_name": linkedin_profile.full_name,
            "headline": linkedin_profile.headline,
            "skills": linkedin_profile.skills,
        }

    if github_profile:
        context["github"] = {
            "username": github_profile.username,
            "top_languages": github_profile.top_languages,
            "notable_repos": github_profile.notable_repos[:5] if isinstance(github_profile.notable_repos, list) else [],
        }

    try:
        result = await ai_client.generate_json("content_calendar.j2", context)
        entries = result.get("entries", [])
        strategy_notes = result.get("strategy_notes", "")
    except Exception:
        entries = _fallback_entries(weeks, frequency, target_role)
        strategy_notes = "AI generation failed. Using default template."

    start = date.today()
    end = start + timedelta(weeks=weeks)

    calendar = ContentCalendar(
        target_role_id=target_role.id,
        start_date=start,
        end_date=end,
        posting_frequency=frequency,
        entries=entries,
        strategy_notes=strategy_notes,
    )
    db.add(calendar)
    await db.commit()
    await db.refresh(calendar)
    return calendar


def _fallback_entries(weeks: int, frequency: str, target_role: TargetRole) -> list[dict]:
    posts_per_week = {"2x_week": 2, "3x_week": 3, "daily": 5}.get(frequency, 3)
    post_days = {2: [1, 3], 3: [1, 2, 4], 5: [0, 1, 2, 3, 4]}[posts_per_week]
    day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    categories = ["technical", "open_to_work", "engagement", "milestone"]
    skills = target_role.key_skills if isinstance(target_role.key_skills, list) else []

    entries = []
    current = date.today()
    cat_idx = 0

    for week in range(weeks):
        week_start = current + timedelta(weeks=week)
        for day_offset in post_days:
            post_date = week_start + timedelta(days=(day_offset - week_start.weekday()) % 7)
            if post_date < current:
                post_date += timedelta(weeks=1)

            category = categories[cat_idx % len(categories)]
            cat_idx += 1

            topic = _default_topic(category, skills, week)
            entries.append(
                {
                    "date": post_date.isoformat(),
                    "day": day_names[post_date.weekday()],
                    "type": category,
                    "topic": topic,
                    "status": "planned",
                }
            )

    return entries


def _default_topic(category: str, skills: list, week: int) -> str:
    skill = skills[week % len(skills)] if skills else "your tech stack"
    topics = {
        "technical": f"Technical deep-dive on {skill}",
        "open_to_work": "Share what you're looking for in your next role",
        "engagement": f"Poll: What's your preferred tool for {skill}?",
        "milestone": "Share a recent project achievement or learning",
    }
    return topics.get(category, "Share an insight from your work")
