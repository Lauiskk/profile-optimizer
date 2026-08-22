# PATTERNS/architecture.md — Core Architecture & Backend

## 1. Backend Runtime
- **Next.js API Routes & Server Actions**: Server-side logic resides strictly inside the `app/api/` or dedicated `actions/` directories.
- **Environment Isolation**: The app must run seamlessly in Vercel with serverless functions.

## 2. Database (Supabase)
- **RLS (Row Level Security)**: All tenant data must be protected via RLS policies in PostgreSQL.
- **Session Auth**: Endpoints must extract the tenant ID from the Supabase auth token. Never allow cross-tenant data fetching.
- **ORM**: Use Prisma or Drizzle ORM to maintain type safety.

## 3. DevOps & Observability
- **CI/CD**: GitHub Actions must pass linting and type-checking before deployment.
- **Errors**: Sentry is used for catching and reporting stack traces in production.
- **Logs**: Forward production logs to Grafana Cloud.
