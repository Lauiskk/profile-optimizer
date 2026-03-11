from dataclasses import dataclass, field

from src.models.profile import TargetRole
from src.services import ai_client


@dataclass
class BooleanSearch:
    platform: str
    description: str
    query: str
    explanation: str = ""
    tips: list[str] = field(default_factory=list)


async def generate_boolean_searches(target_role: TargetRole) -> list[BooleanSearch]:
    # Build deterministic base searches
    searches = [
        _build_linkedin_job_search(target_role),
        _build_google_xray_search(target_role),
        _build_github_search(target_role),
    ]

    # Enhance with AI
    try:
        result = await ai_client.generate_json(
            "generate_boolean_search.j2",
            {
                "target_role": {
                    "title": target_role.title,
                    "seniority": target_role.seniority,
                    "key_skills": target_role.key_skills,
                    "target_locations": target_role.target_locations,
                },
            },
        )
        for ai_search in result.get("searches", []):
            searches.append(
                BooleanSearch(
                    platform=ai_search.get("platform", "Custom"),
                    description=ai_search.get("description", ""),
                    query=ai_search.get("query", ""),
                    explanation=ai_search.get("explanation", ""),
                    tips=ai_search.get("tips", []),
                )
            )
    except Exception:
        pass

    return searches


def _build_linkedin_job_search(role: TargetRole) -> BooleanSearch:
    title = role.title
    skills = role.key_skills if isinstance(role.key_skills, list) else []
    locations = role.target_locations if isinstance(role.target_locations, list) else []

    # Title variants
    title_parts = [f'"{title}"']
    if "senior" in title.lower():
        title_parts.append(f'"{title.lower().replace("senior ", "")}"')
    if "engineer" in title.lower():
        title_parts.append(f'"{title.lower().replace("engineer", "developer")}"')

    title_clause = f"({' OR '.join(title_parts)})"

    # Skills clause
    skill_clause = ""
    if skills:
        skill_terms = [f'"{s}"' if " " in s else s for s in skills[:5]]
        skill_clause = f" AND ({' OR '.join(skill_terms)})"

    # Location clause
    loc_clause = ""
    if locations:
        loc_terms = [f'"{l}"' if " " in l else l for l in locations]
        loc_clause = f" AND ({' OR '.join(loc_terms)})"

    # Exclusions based on seniority
    exclusions = ""
    if role.seniority in ("senior", "staff", "principal", "lead"):
        exclusions = ' NOT (intern OR internship OR junior OR "entry level")'
    elif role.seniority == "mid":
        exclusions = " NOT (intern OR internship)"

    query = f"{title_clause}{skill_clause}{loc_clause}{exclusions}"

    return BooleanSearch(
        platform="LinkedIn Jobs",
        description="Search for jobs directly on LinkedIn using boolean operators in the search bar.",
        query=query.strip(),
        explanation=(
            "- OR: matches any of the terms (title variants, skill alternatives)\n"
            "- AND: requires all groups to match\n"
            "- NOT: excludes unwanted results\n"
            '- "quotes": exact phrase matching\n'
            "- Parentheses: groups terms together"
        ),
        tips=[
            "Paste this into the LinkedIn job search bar",
            "Save the search for daily email alerts",
            "Also try in the Posts search to find hiring managers posting directly",
            'Filter by "1st connections" to find warm leads',
        ],
    )


def _build_google_xray_search(role: TargetRole) -> BooleanSearch:
    title = role.title
    skills = role.key_skills if isinstance(role.key_skills, list) else []

    skill_part = f' ({" OR ".join(skills[:3])})' if skills else ""
    query = f'site:linkedin.com/in/ "{title}"{skill_part} "hiring" OR "looking for" OR "open role"'

    return BooleanSearch(
        platform="Google X-Ray (LinkedIn)",
        description="Use Google to search LinkedIn profiles of people who are hiring. This finds posts and profiles that LinkedIn's own search might miss.",
        query=query,
        explanation=(
            '- site:linkedin.com/in/ restricts results to LinkedIn profiles\n'
            '- "hiring" OR "looking for" finds people actively recruiting\n'
            "- Combine with your target title and skills"
        ),
        tips=[
            "Use Google.com for this search, not LinkedIn",
            "Click through to profiles and check their recent posts",
            "Send a connection request mentioning you saw they're hiring",
        ],
    )


def _build_github_search(role: TargetRole) -> BooleanSearch:
    skills = role.key_skills if isinstance(role.key_skills, list) else []
    skill_part = " ".join(skills[:3]) if skills else role.title

    query = f"{skill_part} hiring remote in:readme,description"

    return BooleanSearch(
        platform="GitHub Search",
        description="Find organizations and repos that mention hiring in their README or description.",
        query=query,
        explanation=(
            "- Search for repos/orgs mentioning hiring + your skills\n"
            "- in:readme,description limits where GitHub searches\n"
            "- Look at the organization pages of repos you find"
        ),
        tips=[
            "Go to github.com/search and use this query",
            "Check the Organizations tab in results",
            "Look at the careers page of companies whose repos you find",
        ],
    )
