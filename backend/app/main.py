from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routes import admin, auth, businesses, dashboard, inquiries, intelligence, opportunities
from .seed import seed


@asynccontextmanager
async def lifespan(app: FastAPI):
    seed()
    yield


app = FastAPI(
    title="BizScout AI API",
    version="1.0.0",
    description="B2B opportunity discovery with explainable AI matching "
                "(product/service 35%, industry 25%, location 15%, requirements 15%, business 10%).",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware, allow_origins=settings.CORS_ORIGINS, allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

for r in (auth.router, businesses.router, opportunities.router, inquiries.router, dashboard.router, admin.router, intelligence.router):
    app.include_router(r)


@app.get("/api/health", tags=["Health"])
def health():
    return {"status": "ok"}
