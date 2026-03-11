from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from src.models.database import init_db
from src.routers import dashboard, profile, optimize, posts, search, projects, calendar


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="ProfileOptimizer", version="0.1.0", lifespan=lifespan)

app.include_router(dashboard.router)
app.include_router(profile.router)
app.include_router(optimize.router)
app.include_router(posts.router)
app.include_router(search.router)
app.include_router(projects.router)
app.include_router(calendar.router)
