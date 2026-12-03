"""ZentroMart backend. Run from the project root:
    uvicorn backend.main:app --reload
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import BASE_DIR, CORS_ORIGINS
from . import (routes_chat, routes_dashboard, routes_orders, routes_tickets,
               routes_voice)

app = FastAPI(title="ZentroMart Support API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["*"],
)

for module in (routes_dashboard, routes_orders, routes_tickets,
               routes_chat, routes_voice):
    app.include_router(module.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}


# Serves the frontend at http://localhost:8000 (must be registered last).
app.mount("/", StaticFiles(directory=BASE_DIR / "frontend", html=True), name="frontend")
