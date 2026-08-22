# profile-optimizer — merged, archived

This project was merged into **[Lauiskk/JobHunter](https://github.com/Lauiskk/JobHunter)**
and is no longer developed here.

It solved half of a problem — analysing a LinkedIn profile and planning content
— whose other half (matching job postings and generating a CV for them) lived
in JobHunter. Keeping them apart meant two databases, two LinkedIn parsers, two
GitHub fetchers and two job matchers, and the two halves had already drifted
far enough that the jobs page read a Postgres table while everything that
writes job records wrote to SQLite. It was permanently empty and could not have
been anything else.

JobHunter became the monorepo rather than the reverse, because it held the git
history of the code worth keeping: the multi-pass CV pipeline, the migrations,
and the test suite.

## Where things went

| Was here | Is now |
|---|---|
| `web/` (Next.js app) | `apps/web/` in JobHunter |
| `engine/` (copy of JobHunter) | deleted — JobHunter *is* that code |
| `AGENTS.md`, `PATTERNS/`, `docs/IMPLEMENTATION_PLAN.md` | `docs/from-profile-optimizer/` in JobHunter |
| `.github/workflows/` | moved to `archived-workflows/` here so GitHub does not run them; `ci.yml` was adapted into JobHunter's CI |
| `terraform/` | kept in place here, and as a `.reference` file in JobHunter; not wired up |
| `src/`, `prompts/`, `tests/` (the Python app) | **still in this repo's history** — see below |

## Recovering the Python app

The final commit deletes the tracked files, so the working tree matches
reality. Nothing is lost: everything is one command away.

```bash
git show 0af47f9 --stat                          # what was here
git show 0af47f9:prompts/generate_post.j2        # any single file
git checkout 0af47f9 -- src prompts tests        # restore it all
```

Two parts are worth reading before the LinkedIn modules get rebuilt in
JobHunter, because the port to TypeScript dropped both:

- **`src/services/profile_analyzer.py`** and **`src/services/github_analyzer.py`**
  — deterministic 100-point rubrics (headline length, summary length,
  experience and skill counts, README quality, 90-day activity, language
  diversity), averaged with the AI score. Free to run, testable, and
  reproducible, which the LLM-only replacement is not.
- **`prompts/*.j2`** — far more specific than the inline strings that replaced
  them. `generate_post.j2` alone has four fully-written post categories
  including open-to-work, plus format rules: 150–300 words, hook in the first
  two lines before the "see more" cutoff, 3–5 hashtags.

## Untracked directories still on disk

`archive/` and `engine/` were never committed and are safe to delete. `archive/`
is byte-identical to this repo's own history (plus a virtualenv); `engine/` was
a copy of JobHunter.

⚠️ Both contain a `.env` with **live API keys** — Anthropic, OpenAI, two Gemini
keys and a GitHub token, duplicated across directories by a copy operation.
Rotate them.
