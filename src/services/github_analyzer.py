import base64
from datetime import datetime, timedelta

import httpx

from src.config import settings
from src.models.profile import GitHubProfile


def _headers() -> dict:
    h = {"Accept": "application/vnd.github.v3+json"}
    if settings.github_token:
        h["Authorization"] = f"token {settings.github_token}"
    return h


async def fetch_github_profile(username: str) -> GitHubProfile:
    # Handle full URL input (e.g. "https://github.com/username")
    username = username.strip().rstrip("/")
    if "github.com/" in username:
        username = username.split("github.com/")[-1].split("/")[0]

    async with httpx.AsyncClient(headers=_headers(), timeout=30) as client:
        # Fetch user profile
        user_resp = await client.get(f"https://api.github.com/users/{username}")
        user_resp.raise_for_status()
        user = user_resp.json()

        # Fetch repos (up to 100, sorted by updated)
        repos_resp = await client.get(
            f"https://api.github.com/users/{username}/repos",
            params={"per_page": 100, "sort": "updated"},
        )
        repos_resp.raise_for_status()
        repos = repos_resp.json()

        # Fetch profile README
        readme_content = None
        try:
            readme_resp = await client.get(
                f"https://api.github.com/repos/{username}/{username}/readme"
            )
            if readme_resp.status_code == 200:
                readme_data = readme_resp.json()
                readme_content = base64.b64decode(readme_data["content"]).decode("utf-8")
        except Exception:
            pass

        # Calculate language distribution
        language_counts: dict[str, int] = {}
        for repo in repos:
            if repo.get("language"):
                language_counts[repo["language"]] = language_counts.get(repo["language"], 0) + 1

        total = sum(language_counts.values()) or 1
        top_languages = {
            lang: round(count / total * 100, 1)
            for lang, count in sorted(language_counts.items(), key=lambda x: -x[1])[:10]
        }

        # Notable repos (by stars)
        notable = sorted(repos, key=lambda r: r.get("stargazers_count", 0), reverse=True)[:10]
        notable_repos = [
            {
                "name": r["name"],
                "description": r.get("description", ""),
                "stars": r.get("stargazers_count", 0),
                "forks": r.get("forks_count", 0),
                "language": r.get("language", ""),
                "url": r.get("html_url", ""),
                "updated_at": r.get("updated_at", ""),
            }
            for r in notable
        ]

        # Pinned repos (approximate - use repos with most stars + topics)
        pinned_repos = notable_repos[:6]

        # Contribution stats (approximate from repos)
        ninety_days_ago = (datetime.utcnow() - timedelta(days=90)).isoformat()
        recent_repos = [r for r in repos if r.get("pushed_at", "") >= ninety_days_ago]

        contribution_stats = {
            "repos_updated_last_90_days": len(recent_repos),
            "total_repos": len(repos),
            "total_stars": sum(r.get("stargazers_count", 0) for r in repos),
            "total_forks": sum(r.get("forks_count", 0) for r in repos),
        }

        # Calculate heuristic score
        score = _calculate_heuristic_score(
            user=user,
            repos=repos,
            readme_content=readme_content,
            top_languages=top_languages,
            contribution_stats=contribution_stats,
        )

        return GitHubProfile(
            username=username,
            bio=user.get("bio"),
            readme_content=readme_content,
            public_repos_count=user.get("public_repos", 0),
            followers=user.get("followers", 0),
            following=user.get("following", 0),
            top_languages=top_languages,
            pinned_repos=pinned_repos,
            contribution_stats=contribution_stats,
            notable_repos=notable_repos,
            heuristic_score=score,
        )


def _calculate_heuristic_score(
    user: dict,
    repos: list,
    readme_content: str | None,
    top_languages: dict,
    contribution_stats: dict,
) -> float:
    score = 0.0
    max_score = 100.0

    # Bio exists and is descriptive (0-15)
    bio = user.get("bio", "") or ""
    if bio:
        score += min(15, len(bio) / 10)

    # Profile README exists and has content (0-20)
    if readme_content:
        readme_len = len(readme_content)
        if readme_len > 500:
            score += 20
        elif readme_len > 200:
            score += 15
        elif readme_len > 50:
            score += 10
        else:
            score += 5

    # Repos have descriptions (0-15)
    repos_with_desc = sum(1 for r in repos if r.get("description"))
    if repos:
        desc_ratio = repos_with_desc / len(repos)
        score += desc_ratio * 15

    # Recent activity (0-15)
    recent = contribution_stats.get("repos_updated_last_90_days", 0)
    if recent >= 5:
        score += 15
    elif recent >= 3:
        score += 10
    elif recent >= 1:
        score += 5

    # Stars (social proof) (0-10)
    total_stars = contribution_stats.get("total_stars", 0)
    if total_stars >= 50:
        score += 10
    elif total_stars >= 10:
        score += 7
    elif total_stars >= 1:
        score += 3

    # Language diversity (0-10)
    if len(top_languages) >= 3:
        score += 10
    elif len(top_languages) >= 2:
        score += 7
    elif len(top_languages) >= 1:
        score += 3

    # Number of repos (0-10)
    num_repos = len(repos)
    if num_repos >= 20:
        score += 10
    elif num_repos >= 10:
        score += 7
    elif num_repos >= 5:
        score += 5
    elif num_repos >= 1:
        score += 2

    # Followers (0-5)
    followers = user.get("followers", 0)
    if followers >= 50:
        score += 5
    elif followers >= 10:
        score += 3
    elif followers >= 1:
        score += 1

    return min(score, max_score)
