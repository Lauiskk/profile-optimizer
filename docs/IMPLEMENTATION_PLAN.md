# Implementation Plan: Next.js Enterprise Full-Stack Migration

This plan outlines the strategy for migrating the current Python/FastAPI project to a modern, enterprise-grade Node.js full-stack platform. The architecture is designed to reflect industry best practices, utilizing modern frameworks, robust DevOps, an AI-driven development workflow, and a premium "Classical" frontend aesthetic.

## User Review Required

> [!IMPORTANT]  
> Please review the updated architectural decisions, especially the AI-driven development workflow and the specific design direction. Once approved, we will begin scaffolding the new project.

## Proposed Changes

We will restructure the project into a modern full-stack Next.js repository, heavily guided by explicit development patterns.

### 1. AI-Driven Development Pattern (CyberAI Methodology)
Following the pattern observed in your `cyberai` project, we will implement a strict, markdown-driven AI development workflow:
*   **Central Steering (`AGENTS.md`)**: A root file containing non-negotiable rules for AI agents and human developers (e.g., "1 file per change", "no changes on main branch").
*   **Domain Patterns (`PATTERNS/`)**: Specific markdown files dictating how distinct parts of the application should be built (e.g., `frontend.md`, `database.md`, `security.md`).
*   **Spec-Driven Development (SDD)**: All features must start with an approved specification (in a `TASK.md` or similar format) before any code is written.

### 2. Frontend Architecture & "Guildhall" Design Pattern
*   **Framework**: Next.js 14+ (App Router).
*   **Styling**: Tailwind CSS configured to rigorously follow the **Guildhall Design Directions**.
    *   *Aesthetic*: "Classical" — elegant serif typography (e.g., Cormorant for display, Lora for body), hairline-parted columns, and precise typographic rhythms.
    *   *Color Palette*: Restrained light/archival tones with gold/gilt accents (`#color-accent-700`).
    *   *Imagery*: "Tipped-in plate" style photographs with archival matting.
*   **Animations & 3D**: Subtle Framer Motion transitions and React Three Fiber (R3F) for interactive elements, seamlessly blended into the classic aesthetic.

### 3. Backend & Data Layer (Node.js)
*   **Runtime**: Node.js via Next.js Server Actions and API Routes.
*   **Database & Auth**: **Supabase** (PostgreSQL) leveraging Row Level Security (RLS) for tenant isolation, mirroring the strict database session rules from the CyberAI pattern.
*   **ORM**: Prisma or Drizzle ORM for type-safe database interactions.

### 4. DevOps & Infrastructure (Free Tier Focus)
*   **CI/CD Pipeline**: **GitHub Actions**.
    *   *Continuous Integration*: Automated Linting (ESLint), Type Checking (TypeScript), and testing on every Pull Request.
    *   *Continuous Deployment*: Free, automated deployments to **Vercel** (for the Next.js app) upon merging to `main`.
*   **Infrastructure as Code (IaC)**: **Terraform** using a local state file committed to the repository (or Terraform Cloud free tier) to manage Supabase, Vercel, and GitHub secrets without incurring costs.
*   **Observability**: 
    *   **Grafana Cloud (Free Tier)**: For aggregating logs and metrics (Loki/Prometheus).
    *   **Sentry (Free Tier)**: For real-time stacktraces, error tracking, and performance monitoring.

### 5. Step-by-Step Execution

1.  **Phase 1: Project Scaffolding & Pattern Setup**
    *   Initialize Next.js project with TypeScript and Tailwind CSS.
    *   Create the `AGENTS.md` and `PATTERNS/` directory structure to govern future development.
2.  **Phase 2: Infrastructure & CI/CD**
    *   Write Terraform scripts to provision Vercel and Supabase.
    *   Set up GitHub Actions workflows (`ci.yml` and `cd.yml`).
3.  **Phase 3: Observability Integration**
    *   Integrate Sentry SDK for error tracking.
    *   Configure logging output to forward to Grafana Cloud.
4.  **Phase 4: Core Integration & Design Implementation**
    *   Implement the Guildhall typography and layout system in Tailwind.
    *   Integrate Supabase (Auth & Database).
5.  **Phase 5: Feature Migration**
    *   Rebuild existing features following the approved SDD patterns.

## Verification Plan

### Automated Tests
*   `npm run lint` and `npm run type-check` will pass.
*   GitHub Actions CI workflow will successfully build the project.

### Manual Verification
*   Verify the Vercel deployment URL is live and functional.
*   Trigger a deliberate error and verify the stacktrace appears in **Sentry**.
*   Check **Grafana Cloud** to ensure logs are being ingested.
*   Review the frontend aesthetics against the Guildhall `index.html` reference.
