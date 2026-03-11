from src.models.profile import GitHubProfile, TargetRole
from src.services import ai_client


async def suggest_projects(
    target_role: TargetRole,
    github_profile: GitHubProfile | None,
) -> list[dict]:
    context = {
        "target_role": {
            "title": target_role.title,
            "seniority": target_role.seniority,
            "key_skills": target_role.key_skills,
            "target_locations": target_role.target_locations,
        },
        "github": None,
    }

    if github_profile:
        context["github"] = {
            "username": github_profile.username,
            "bio": github_profile.bio,
            "top_languages": github_profile.top_languages,
            "notable_repos": github_profile.notable_repos[:10] if isinstance(github_profile.notable_repos, list) else [],
            "contribution_stats": github_profile.contribution_stats,
            "heuristic_score": github_profile.heuristic_score,
        }

    try:
        result = await ai_client.generate_json("suggest_projects.j2", context)
        return result.get("projects", [])
    except Exception:
        return _fallback_suggestions(target_role, github_profile)


def _fallback_suggestions(
    target_role: TargetRole,
    github_profile: GitHubProfile | None,
) -> list[dict]:
    skills = target_role.key_skills if isinstance(target_role.key_skills, list) else []
    suggestions = []

    suggestions.append(
        {
            "name": f"{target_role.title} Portfolio Project",
            "type": "new_project",
            "description": f"Build a project demonstrating your {', '.join(skills[:3])} skills with clean architecture, tests, and CI/CD.",
            "technologies": skills[:5],
            "milestones": [
                "Set up project structure with README",
                "Implement core functionality",
                "Add comprehensive tests",
                "Set up CI/CD pipeline",
                "Add Docker support",
                "Write documentation",
            ],
            "time_estimate": "2-3 weeks",
            "relevance": f"Directly demonstrates skills relevant to {target_role.title} roles.",
        }
    )

    suggestions.append(
        {
            "name": "Open Source Contribution",
            "type": "open_source",
            "description": "Contribute to a popular open source project in your tech stack. Start with documentation or small bug fixes.",
            "technologies": skills[:3],
            "milestones": [
                "Find 3 repos using your target technologies",
                "Read contributing guidelines",
                "Submit a documentation PR",
                "Submit a bug fix PR",
                "Engage in issue discussions",
            ],
            "time_estimate": "Ongoing, 2-4 hours/week",
            "relevance": "Shows collaboration skills and familiarity with professional workflows.",
        }
    )

    if github_profile and github_profile.notable_repos:
        repo = github_profile.notable_repos[0] if isinstance(github_profile.notable_repos, list) else {}
        if repo:
            suggestions.append(
                {
                    "name": f"Improve {repo.get('name', 'existing repo')}",
                    "type": "improve_existing",
                    "description": f"Enhance your most notable repo to make it more impressive.",
                    "technologies": [repo.get("language", "")] if repo.get("language") else skills[:2],
                    "milestones": [
                        "Add or improve README with architecture diagram",
                        "Add unit and integration tests",
                        "Set up GitHub Actions CI",
                        "Add Docker/docker-compose support",
                        "Create tagged releases",
                    ],
                    "time_estimate": "1-2 weeks",
                    "relevance": "Polishing existing work shows attention to quality.",
                }
            )

    return suggestions
