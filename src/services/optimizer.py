from sqlalchemy.ext.asyncio import AsyncSession

from src.models.optimization import AnalysisRun, Suggestion
from src.models.profile import GitHubProfile, LinkedInProfile, TargetRole
from src.services import ai_client


async def generate_suggestions(
    db: AsyncSession,
    analysis: AnalysisRun,
    target_role: TargetRole,
    linkedin_profile: LinkedInProfile | None,
    github_profile: GitHubProfile | None,
) -> list[Suggestion]:
    suggestions = []

    target_context = {
        "title": target_role.title,
        "seniority": target_role.seniority,
        "key_skills": target_role.key_skills,
        "target_locations": target_role.target_locations,
    }

    if linkedin_profile:
        # Optimize headline
        if linkedin_profile.headline:
            suggestion = await _optimize_section(
                template="optimize_headline.j2",
                category="headline",
                section_label="LinkedIn Headline",
                original_text=linkedin_profile.headline,
                context={
                    "current_headline": linkedin_profile.headline,
                    "skills": linkedin_profile.skills,
                    "experiences": linkedin_profile.experiences,
                    "target_role": target_context,
                },
            )
            suggestions.append(suggestion)

        # Optimize summary
        if linkedin_profile.summary:
            suggestion = await _optimize_section(
                template="optimize_summary.j2",
                category="summary",
                section_label="LinkedIn Summary / About",
                original_text=linkedin_profile.summary,
                context={
                    "current_summary": linkedin_profile.summary,
                    "headline": linkedin_profile.headline,
                    "skills": linkedin_profile.skills,
                    "experiences": linkedin_profile.experiences,
                    "target_role": target_context,
                },
            )
            suggestions.append(suggestion)

        # Optimize each experience entry
        if isinstance(linkedin_profile.experiences, list):
            for i, exp in enumerate(linkedin_profile.experiences):
                desc = exp.get("description", "")
                if desc:
                    suggestion = await _optimize_section(
                        template="optimize_experience.j2",
                        category="experience",
                        section_label=f"{exp.get('title', 'Role')} at {exp.get('company', 'Company')}",
                        original_text=desc,
                        context={
                            "current_description": desc,
                            "job_title": exp.get("title", ""),
                            "company": exp.get("company", ""),
                            "target_role": target_context,
                        },
                    )
                    suggestions.append(suggestion)

    if github_profile:
        # Optimize GitHub bio
        if github_profile.bio:
            suggestion = await _optimize_section(
                template="optimize_headline.j2",
                category="github_bio",
                section_label="GitHub Bio",
                original_text=github_profile.bio,
                context={
                    "current_headline": github_profile.bio,
                    "skills": list(github_profile.top_languages.keys()) if github_profile.top_languages else [],
                    "experiences": [],
                    "target_role": target_context,
                },
            )
            suggestions.append(suggestion)

        # Optimize GitHub README
        if github_profile.readme_content:
            suggestion = await _optimize_section(
                template="optimize_summary.j2",
                category="github_readme",
                section_label="GitHub Profile README",
                original_text=github_profile.readme_content,
                context={
                    "current_summary": github_profile.readme_content,
                    "headline": github_profile.bio or "",
                    "skills": list(github_profile.top_languages.keys()) if github_profile.top_languages else [],
                    "experiences": [],
                    "target_role": target_context,
                },
            )
            suggestions.append(suggestion)

    # Save all suggestions
    for s in suggestions:
        s.analysis_run_id = analysis.id
        db.add(s)
    await db.commit()

    return suggestions


async def _optimize_section(
    template: str,
    category: str,
    section_label: str,
    original_text: str,
    context: dict,
) -> Suggestion:
    try:
        result = await ai_client.generate_json(template, context)
        suggested = result.get("suggested_text", original_text)
        # AI may return a list of bullet points — join into a string
        if isinstance(suggested, list):
            suggested = "\n".join(str(item) for item in suggested)
        reasoning = result.get("reasoning", "")
        if isinstance(reasoning, list):
            reasoning = " ".join(str(item) for item in reasoning)
        return Suggestion(
            category=category,
            section_label=section_label,
            original_text=original_text,
            suggested_text=str(suggested),
            reasoning=str(reasoning),
            impact_score=int(result.get("impact_score", 3)),
        )
    except Exception as e:
        return Suggestion(
            category=category,
            section_label=section_label,
            original_text=original_text,
            suggested_text=original_text,
            reasoning="AI optimization is temporarily unavailable. Please try again later.",
            impact_score=1,
        )
