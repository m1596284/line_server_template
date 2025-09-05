from fastapi import APIRouter
from domains.user_management.routers import user_routes
from domains.message_processing.routers import line_webhook_routes

api_router = APIRouter()

# Routes management
api_router.include_router(user_routes.router)
api_router.include_router(line_webhook_routes.router)
