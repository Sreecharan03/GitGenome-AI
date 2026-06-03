from fastapi import APIRouter

from app.api.v1 import repositories, analysis, portfolio, jobs, search, users, profiles

api_router = APIRouter()

api_router.include_router(repositories.router, prefix="/repositories", tags=["Repositories"])
api_router.include_router(analysis.router,     prefix="/analysis",     tags=["Analysis"])
api_router.include_router(portfolio.router,    prefix="/portfolio",    tags=["Portfolio"])
api_router.include_router(jobs.router,         prefix="/jobs",         tags=["Jobs"])
api_router.include_router(search.router,       prefix="/search",       tags=["Search"])
api_router.include_router(users.router,        prefix="/users",        tags=["Users"])
api_router.include_router(profiles.router,     prefix="/profiles",     tags=["Profiles"])
