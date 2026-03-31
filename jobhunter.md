# JobHunter - Job Search Engine & Auto-Apply Tool

## Scope

A personal tool that automates the job hunting process end-to-end: profile analysis, multi-board job searching, AI-powered matching, tailored resume generation, and application tracking.

### Core Features
1. **Profile Analysis** - Extract skills/experience from LinkedIn export, GitHub API, or portfolio URL
2. **Multi-Board Job Search** - Search 10+ job boards simultaneously (APIs + scrapers)
3. **AI Smart Matching** - Score each job against your profile (strong/possible/not a fit)
4. **Resume Generation** - ATS-optimized PDF + DOCX tailored per job posting
5. **Cover Letter Generation** - AI-written cover letters per job
6. **Guided Apply** - Instructions + open browser for each application
7. **Application Dashboard** - Track status of all applications
8. **Location-Aware** - User configures city for local jobs + remote worldwide

---

## Architecture

### Tech Stack
| Layer | Technology | Why |
|-------|-----------|-----|
| Backend | Python 3.12 + FastAPI | Best AI/scraping ecosystem, async support |
| Database | SQLAlchemy + SQLite (aiosqlite) | Zero config, single file, perfect for personal use |
| Scraping | python-jobspy, Playwright, httpx, BeautifulSoup | Cover API-based and JS-rendered boards |
| AI | anthropic + openai SDKs (unified wrapper) | Flexible provider support |
| PDF | WeasyPrint (HTML-to-PDF) | Design resumes in HTML/CSS, clean text layer |
| DOCX | python-docx | ATS-preferred format alternative |
| Templates | Jinja2 | Resume templates + web UI |
| CLI | Typer | Headless operation alongside web UI |
| Migrations | Alembic | Database schema evolution |

### Architecture Pattern
Modular monolith - single Python project with clearly separated modules. No microservices overhead for a personal tool.

---

## Project Structure

```
jobhunter/
├── pyproject.toml
├── alembic.ini
├── alembic/
│   └── versions/
├── config/
│   ├── settings.py                 # Pydantic Settings (env vars, API keys, city)
│   └── .env.example
├── src/
│   ├── __init__.py
│   ├── main.py                     # FastAPI app entry point
│   ├── database.py                 # SQLAlchemy async engine + session
│   ├── models/
│   │   ├── __init__.py
│   │   ├── profile.py              # UserProfile, Skill, Experience, Education
│   │   ├── job.py                  # JobPosting, JobBoard
│   │   └── application.py          # Application, GeneratedResume
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── profile.py
│   │   ├── job.py
│   │   └── application.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── profile.py              # POST /profile/import, GET /profile
│   │   ├── jobs.py                 # POST /jobs/search, GET /jobs
│   │   ├── applications.py         # POST /apply, GET /applications
│   │   └── dashboard.py            # GET /dashboard (HTML)
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ai_client.py            # Unified AI client (Claude + OpenAI)
│   │   ├── profile_extractor.py    # Orchestrates profile extraction
│   │   ├── job_searcher.py         # Orchestrates multi-board search
│   │   ├── job_matcher.py          # AI-powered matching
│   │   ├── resume_generator.py     # Tailored resume generation
│   │   ├── cover_letter_generator.py
│   │   └── applicator.py           # Guided-apply logic
│   ├── scrapers/
│   │   ├── __init__.py
│   │   ├── base.py                 # Abstract BaseScraper
│   │   ├── registry.py             # Scraper registry + factory
│   │   ├── linkedin_profile.py     # LinkedIn export parser
│   │   ├── github_profile.py       # GitHub API extractor
│   │   ├── portfolio_scraper.py    # Generic portfolio scraper
│   │   ├── jobspy_scraper.py       # python-jobspy wrapper
│   │   ├── remoteok_scraper.py     # RemoteOK JSON API
│   │   ├── himalayas_scraper.py    # Himalayas API
│   │   ├── remotar_scraper.py      # Remotar (Brazilian board)
│   │   ├── wellfound_scraper.py    # WellFound (Playwright)
│   │   └── generic_scraper.py      # Configurable Playwright scraper
│   ├── resume/
│   │   ├── __init__.py
│   │   ├── builder.py              # Assembles resume data via AI
│   │   ├── renderer.py             # HTML-to-PDF (WeasyPrint) + DOCX
│   │   └── templates/
│   │       ├── ats_classic.html    # Clean single-column ATS template
│   │       ├── ats_modern.html     # Slightly styled ATS-safe template
│   │       └── base.css
│   ├── ui/
│   │   └── templates/
│   │       ├── base.html
│   │       ├── dashboard.html
│   │       ├── profile.html
│   │       ├── jobs.html
│   │       └── applications.html
│   └── utils/
│       ├── __init__.py
│       ├── rate_limiter.py         # Token bucket rate limiter
│       └── text_utils.py           # Text cleaning helpers
├── tests/
│   ├── conftest.py
│   ├── test_profile_extractor.py
│   ├── test_job_matcher.py
│   └── test_resume_generator.py
├── scripts/
│   ├── seed_profile.py             # CLI: import profile
│   └── run_search.py               # CLI: run full search
└── data/
    └── resumes/                    # Generated PDFs output
```

---

## Data Models

### UserProfile
| Column | Type | Notes |
|--------|------|-------|
| id | Integer PK | |
| full_name | String | |
| email | String | |
| phone | String | nullable |
| city | String | For local job search |
| country | String | e.g. "Brazil" |
| linkedin_url | String | nullable |
| github_url | String | nullable |
| portfolio_url | String | nullable |
| headline | String | e.g. "Senior Backend Engineer" |
| summary | Text | Professional summary |
| raw_data | JSON | Full extracted data for AI context |
| created_at | DateTime | |
| updated_at | DateTime | |

### Skill
| Column | Type |
|--------|------|
| id | Integer PK |
| profile_id | FK -> UserProfile |
| name | String |
| category | String | "language", "framework", "tool" |
| years_experience | Float | nullable |

### Experience
| Column | Type |
|--------|------|
| id | Integer PK |
| profile_id | FK -> UserProfile |
| company | String |
| title | String |
| start_date | Date |
| end_date | Date | nullable = current |
| description | Text |
| technologies | JSON |

### Education
| Column | Type |
|--------|------|
| id | Integer PK |
| profile_id | FK -> UserProfile |
| institution | String |
| degree | String |
| field | String |
| start_date | Date |
| end_date | Date |

### JobPosting
| Column | Type | Notes |
|--------|------|-------|
| id | Integer PK | |
| external_id | String | ID from source board |
| board | String | "remoteok", "linkedin", etc. |
| title | String | |
| company | String | |
| location | String | |
| is_remote | Boolean | |
| job_type | String | full-time, contract, etc. |
| description | Text | Full job description |
| requirements | Text | nullable |
| salary_min | Integer | nullable |
| salary_max | Integer | nullable |
| salary_currency | String | nullable |
| url | String | Direct link to apply |
| posted_at | DateTime | nullable |
| scraped_at | DateTime | |
| match_score | Float | 0.0-1.0 |
| match_tier | String | "strong", "possible", "not_a_fit" |
| match_reasoning | Text | AI explanation |
| status | String | "new", "matched", "applied", "rejected", "interview" |

### Application
| Column | Type |
|--------|------|
| id | Integer PK |
| job_id | FK -> JobPosting |
| profile_id | FK -> UserProfile |
| resume_path | String |
| cover_letter_path | String | nullable |
| applied_at | DateTime | nullable |
| apply_method | String | "auto", "guided", "manual" |
| status | String | "pending", "applied", "responded", "rejected", "interview" |
| notes | Text | nullable |

---

## Module Details

### AI Client (`services/ai_client.py`)
Unified wrapper for Claude and OpenAI:
```python
class AIClient:
    async def complete(self, system: str, user: str, response_format=None) -> str | dict
```
- Configurable provider via `AI_PROVIDER` env var
- Structured output support (tool use for Claude, response_format for OpenAI)
- Fallback JSON parsing from markdown

### Profile Extraction
- **LinkedIn**: Parse ZIP export from "Settings > Data Privacy > Get a copy of your data" (CSV files inside)
- **GitHub**: REST API - repos, languages, contribution stats, README, pinned repos
- **Portfolio**: Playwright renders page, AI extracts structured data
- After raw extraction, AI normalizes to: `{skills, experiences, summary, target_roles}`

### Job Scraping
Three tiers by reliability:
1. **API-based** (reliable): RemoteOK (`/api` JSON), Himalayas, Arbeitnow
2. **JobSpy library**: LinkedIn, Indeed, Glassdoor, ZipRecruiter, Google Jobs
3. **Custom Playwright**: WellFound, Arc.dev, Remotar, JustRemote

Each scraper implements `BaseScraper`:
```python
class BaseScraper(ABC):
    async def search(self, query, location, remote, **filters) -> list[JobPosting]
    async def get_job_details(self, job_url) -> JobPosting
```

Location logic: user's city -> local in-person search; remote=True -> worldwide search. Results merged and deduplicated.

### Smart Matching
1. Pre-filter obvious non-matches (keyword-based)
2. Batch 5-10 jobs per AI prompt
3. AI scores: match_score (0-1), match_tier, reasoning
4. Store in JobPosting record, sort by score

### Resume Generation
- AI tailors: summary, bullet points, skill ordering per job description
- Jinja2 HTML template rendered to PDF via WeasyPrint
- ATS principles: single column, no graphics, standard headers, clean fonts
- Also generates DOCX via python-docx
- Output: `data/resumes/{job_id}_{company}_{date}.pdf`

### Apply Flow
Three modes:
1. **Direct-link**: Opens URL in browser + provides resume
2. **Guided**: Resume PDF + cover letter + checklist instructions
3. **Semi-auto** (stretch): Playwright fills Lever/Greenhouse forms, pauses before submit

---

## Dependencies

```toml
[project]
dependencies = [
    "fastapi>=0.115.0",
    "uvicorn[standard]>=0.30.0",
    "sqlalchemy[asyncio]>=2.0.0",
    "aiosqlite>=0.20.0",
    "alembic>=1.13.0",
    "pydantic>=2.9.0",
    "pydantic-settings>=2.5.0",
    "anthropic>=0.40.0",
    "openai>=1.50.0",
    "python-jobspy>=1.1.0",
    "playwright>=1.48.0",
    "beautifulsoup4>=4.12.0",
    "lxml>=5.0.0",
    "httpx>=0.27.0",
    "weasyprint>=62.0",
    "python-docx>=1.1.0",
    "jinja2>=3.1.0",
    "typer>=0.12.0",
    "rich>=13.0.0",
    "python-multipart>=0.0.9",
]
```

---

## Implementation Plan

### Phase 1: Foundation
- [ ] `uv init jobhunter` + configure pyproject.toml
- [ ] Create `config/settings.py` with Pydantic Settings
- [ ] Set up `src/database.py` with async SQLAlchemy
- [ ] Define all ORM models
- [ ] Set up Alembic + initial migration
- [ ] Create FastAPI app shell with health check
- [ ] Build `services/ai_client.py` (Claude + OpenAI)

### Phase 2: Profile Ingestion
- [ ] `scrapers/github_profile.py` - GitHub REST API
- [ ] `scrapers/linkedin_profile.py` - Parse LinkedIn ZIP export
- [ ] `scrapers/portfolio_scraper.py` - Playwright + AI extraction
- [ ] `services/profile_extractor.py` - Orchestrator + AI normalization
- [ ] API endpoint `POST /profile/import` + UI form

### Phase 3: Job Scraping
- [ ] `scrapers/base.py` - Abstract BaseScraper
- [ ] `scrapers/remoteok_scraper.py` - JSON API
- [ ] `scrapers/himalayas_scraper.py` - API
- [ ] `scrapers/jobspy_scraper.py` - python-jobspy wrapper
- [ ] `scrapers/remotar_scraper.py` - Playwright
- [ ] `scrapers/registry.py` - Scraper registry
- [ ] `services/job_searcher.py` - Orchestrator with dedup
- [ ] `utils/rate_limiter.py` - Token bucket
- [ ] API endpoint `POST /jobs/search` + jobs listing UI

### Phase 4: Smart Matching
- [ ] `services/job_matcher.py` - AI scoring
- [ ] Pre-filtering logic
- [ ] Batch processing (5-10 jobs per prompt)
- [ ] Update jobs UI with match scores + tier filtering

### Phase 5: Resume Generation
- [ ] `resume/templates/ats_classic.html` - ATS HTML template
- [ ] `resume/templates/base.css` - ATS-safe CSS
- [ ] `resume/builder.py` - AI tailoring
- [ ] `resume/renderer.py` - WeasyPrint PDF + python-docx
- [ ] API endpoint `POST /jobs/{id}/generate-resume`

### Phase 6: Cover Letters
- [ ] `services/cover_letter_generator.py`
- [ ] Output: plain text + PDF

### Phase 7: Apply Flow & Dashboard
- [ ] `services/applicator.py` - Guided apply logic
- [ ] Dashboard UI: profile summary, jobs by tier, application pipeline
- [ ] Application status tracking (applied, interview, rejected)
- [ ] CLI commands via Typer

### Phase 8: Polish
- [ ] More scrapers (WellFound, Arc.dev, JustRemote)
- [ ] Tests for critical paths
- [ ] Error handling and logging

---

## Verification
1. Start server: `uvicorn src.main:app --reload`
2. Import profile via GitHub URL + LinkedIn export
3. Trigger job search with target role
4. Verify matched jobs appear ranked by AI score
5. Generate resume for a "strong match" job
6. Confirm PDF is clean, ATS-parseable (test with free ATS parsers)
7. Verify application tracking on dashboard

---

## Job Board Resources (from user's research)

### API-based boards
- RemoteOK: `https://remoteok.com/api`
- Himalayas: `https://himalayas.app`

### Scraper targets
- Remotar: `https://remotar.com.br/`
- WellFound: `https://wellfound.com/`
- Arc.dev: `https://arc.dev/`
- JustRemote: `https://justremote.co/`
- Remote Rocketship: `https://remoterocketship.com`
- PowerToFly: `https://powertofly.com`

### Via python-jobspy
- LinkedIn, Indeed, Glassdoor, ZipRecruiter, Google Jobs

### Additional resources the user shared
- AI tools: Rezi, Resume Worded, Hunter.io, Oaki, InterviewsbyAI
- Newsletters: No Desk Weekly, Remote Jobs and You, NoCommute
- Communities: Reddit WFH, Slack Remotely Founders, Nomads
- Remote-friendly companies: Aha!, Hubstaff, TestGorilla, WeTravel, BeInCrypto, Remote, 10up, Cloudbeds, Jibble Group
