from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import academics, auth, intelligence, operations, resources, workflows
from config.settings import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-Powered Smart Campus & Paperless University Management System",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.frontend_url,
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(workflows.router)
app.include_router(academics.router)
app.include_router(resources.router)
app.include_router(operations.router)
app.include_router(intelligence.router)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "campusos-backend"}
