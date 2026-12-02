from fastapi import APIRouter

from app.api.endpoints import jobs, cv, content, users, auth, analytics


api_router = APIRouter()

api_router.include_router(jobs.router)
api_router.include_router(cv.router)
api_router.include_router(content.router)
api_router.include_router(users.router)
api_router.include_router(auth.router)
api_router.include_router(analytics.router)
