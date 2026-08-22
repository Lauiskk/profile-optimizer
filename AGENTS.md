# AGENTS.md — Platform Steering

> **Single source of truth for AI agents and developers.**
> Adhere to the following rules at all times.

## Non-negotiable Rules

1. **Spec-Driven Development**: Every new feature or architectural change requires an approved spec before writing code.
2. **1 File per Change**: Apply changes file by file. Understand the context before editing.
3. **Database Isolation**: Always ensure you are querying the database using the appropriate tenant session. Do not leak cross-tenant data.
4. **Pattern Adherence**: Follow the exact stylistic and architectural guidelines defined in the `PATTERNS/` directory. If a pattern changes, update the respective markdown file.
5. **No Main Commits**: Do not commit directly to `main` without going through a standard PR and CI process.
