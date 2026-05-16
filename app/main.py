import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from app.api.routes import router

load_dotenv()

app = FastAPI(
    title="AI PDF Agent",
    description="LangGraph-powered agent for generating and editing PDFs using Playwright",
    version="1.0.0",
    docs_url="/docs",      # Swagger UI at /docs
    redoc_url="/redoc",    # ReDoc at /redoc
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1", tags=["PDF Agent"])


@app.get("/", tags=["Root"])
def root():
    return {
        "message": "AI PDF Agent is running",
        "docs":    "/docs",
        "health":  "/api/v1/health",
    }