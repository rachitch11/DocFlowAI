from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.db import init_db
from app.api.v1 import anonymous, auth, users, documents, extractions, reports, ranking
from app.api.v1.dashboards import (
    hr,
    accounting,
    legal,
    real_estate,
    logistics,
    medical,
)

app = FastAPI(
    title="DocFlow AI",
    version="0.1.0",
    description="DocFlow AI – intelligent document automation SaaS",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten later in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def on_startup():
    await init_db()


@app.get("/health")
async def health():
    return {"status": "ok"}


# API v1 routes
app.include_router(anonymous.router, prefix="/api/v1/anonymous", tags=["anonymous"])
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(documents.router, prefix="/api/v1/documents", tags=["documents"])
app.include_router(extractions.router, prefix="/api/v1/extractions", tags=["extractions"])
app.include_router(reports.router, prefix="/api/v1/reports", tags=["reports"])
app.include_router(ranking.router, prefix="/api/v1/ranking", tags=["ranking"])

# Dashboards
app.include_router(hr.router, prefix="/api/v1/dashboards/hr", tags=["dashboard-hr"])
app.include_router(
    accounting.router,
    prefix="/api/v1/dashboards/accounting",
    tags=["dashboard-accounting"],
)
app.include_router(legal.router, prefix="/api/v1/dashboards/legal", tags=["dashboard-legal"])
app.include_router(
    real_estate.router,
    prefix="/api/v1/dashboards/real-estate",
    tags=["dashboard-real-estate"],
)
app.include_router(
    logistics.router,
    prefix="/api/v1/dashboards/logistics",
    tags=["dashboard-logistics"],
)
app.include_router(
    medical.router,
    prefix="/api/v1/dashboards/medical",
    tags=["dashboard-medical"],
)
