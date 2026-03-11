from sqlalchemy.ext.asyncio import AsyncSession

from src.models.optimization import AnalysisRun
from src.models.post import GeneratedPost
from src.models.profile import GitHubProfile, LinkedInProfile, TargetRole
from src.services import ai_client


async def generate_linkedin_post(
    db: AsyncSession,
    category: str,
    analysis: AnalysisRun,
    target_role: TargetRole,
    linkedin_profile: LinkedInProfile | None,
    github_profile: GitHubProfile | None,
) -> GeneratedPost:
    context = {
        "category": category,
        "target_role": {
            "title": target_role.title,
            "seniority": target_role.seniority,
            "key_skills": target_role.key_skills,
            "target_locations": target_role.target_locations,
        },
        "linkedin": None,
        "github": None,
    }

    if linkedin_profile:
        context["linkedin"] = {
            "full_name": linkedin_profile.full_name,
            "headline": linkedin_profile.headline,
            "summary": linkedin_profile.summary,
            "skills": linkedin_profile.skills,
            "experiences": linkedin_profile.experiences[:3] if isinstance(linkedin_profile.experiences, list) else [],
        }

    if github_profile:
        context["github"] = {
            "username": github_profile.username,
            "bio": github_profile.bio,
            "top_languages": github_profile.top_languages,
            "notable_repos": github_profile.notable_repos[:5] if isinstance(github_profile.notable_repos, list) else [],
        }

    try:
        result = await ai_client.generate_json("generate_post.j2", context)
    except Exception as e:
        result = _fallback_post(category, target_role, linkedin_profile)

    post = GeneratedPost(
        analysis_run_id=analysis.id,
        category=category,
        title=result.get("title", f"{category} post"),
        content=result.get("content", ""),
        hashtags=result.get("hashtags", []),
        best_posting_time=result.get("best_posting_time", "Tuesday 9am"),
        call_to_action=result.get("call_to_action"),
        estimated_engagement=result.get("estimated_engagement", "medium"),
    )
    db.add(post)
    await db.commit()
    await db.refresh(post)
    return post


def _fallback_post(
    category: str,
    target_role: TargetRole,
    linkedin_profile: LinkedInProfile | None,
) -> dict:
    name = linkedin_profile.full_name if linkedin_profile else "there"
    skills = ", ".join(target_role.key_skills[:3]) if isinstance(target_role.key_skills, list) else "my tech stack"
    title = target_role.title

    templates = {
        "open_to_work": {
            "title": "Open to Work Announcement",
            "content": (
                f"After an incredible journey, I'm excited to share that I'm exploring new opportunities as a {title}.\n\n"
                f"What I bring to the table:\n"
                f"- Deep expertise in {skills}\n"
                f"- Track record of building scalable, production-ready systems\n"
                f"- Passion for clean architecture and mentoring teams\n\n"
                f"I'm looking for a role where I can make a real impact. If you know of any opportunities or would like to connect, I'd love to hear from you!\n\n"
                f"What's the best advice you've received during a job search?"
            ),
            "hashtags": ["#OpenToWork", "#SoftwareEngineering", "#Hiring"],
        },
        "technical": {
            "title": f"Technical Insight: {skills}",
            "content": (
                f"Something I've learned while working with {skills} that I wish I knew earlier:\n\n"
                f"[Share a specific technical insight or pattern you've discovered]\n\n"
                f"This changed how I approach [specific problem domain].\n\n"
                f"What's a technical lesson that changed your approach? Drop it in the comments!"
            ),
            "hashtags": ["#SoftwareEngineering", "#TechInsights", "#Programming"],
        },
        "milestone": {
            "title": "Project Milestone",
            "content": (
                f"Excited to share a milestone in my latest project!\n\n"
                f"[Describe what you built/achieved]\n\n"
                f"Key technologies: {skills}\n\n"
                f"The biggest challenge was [describe challenge] and here's how I solved it.\n\n"
                f"What project are you most proud of recently?"
            ),
            "hashtags": ["#BuildInPublic", "#SoftwareEngineering", "#Projects"],
        },
        "engagement": {
            "title": "Community Discussion",
            "content": (
                f"Quick poll for my tech community:\n\n"
                f"What's the most underrated skill for a {title}?\n\n"
                f"A) System design thinking\n"
                f"B) Communication and documentation\n"
                f"C) DevOps and deployment knowledge\n"
                f"D) Something else (comment below!)\n\n"
                f"I'll share my take in the comments."
            ),
            "hashtags": ["#TechCommunity", "#SoftwareEngineering", "#Poll"],
        },
    }

    return templates.get(category, templates["technical"])
