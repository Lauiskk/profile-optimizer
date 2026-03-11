import json
from pathlib import Path

import litellm
from jinja2 import Environment, FileSystemLoader

from src.config import settings

_jinja_env = Environment(loader=FileSystemLoader(settings.prompts_dir))


def _get_api_keys() -> list[str]:
    """Return list of API keys to try (primary + fallback)."""
    model = settings.ai_model.lower()
    if model.startswith("gemini/"):
        keys = [settings.gemini_api_key]
        if settings.gemini_api_key_2:
            keys.append(settings.gemini_api_key_2)
        return [k for k in keys if k]
    if model.startswith(("gpt", "o1", "o3")):
        return [settings.openai_api_key]
    return [settings.anthropic_api_key]


async def generate(template_name: str, context: dict) -> str:
    template = _jinja_env.get_template(template_name)
    prompt = template.render(**context)

    keys = _get_api_keys()
    last_error = None

    for api_key in keys:
        try:
            response = await litellm.acompletion(
                model=settings.ai_model,
                messages=[{"role": "user", "content": prompt}],
                api_key=api_key,
            )
            return response.choices[0].message.content
        except Exception as e:
            last_error = e
            # Only retry with next key on rate limit / quota errors
            if "rate" in str(e).lower() or "quota" in str(e).lower() or "429" in str(e):
                continue
            raise

    raise last_error


async def generate_json(template_name: str, context: dict) -> dict | list:
    raw = await generate(template_name, context)

    # Try to extract JSON from markdown code blocks
    if "```json" in raw:
        raw = raw.split("```json")[1].split("```")[0]
    elif "```" in raw:
        raw = raw.split("```")[1].split("```")[0]

    return json.loads(raw.strip())
