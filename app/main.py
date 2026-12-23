import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import customers, dashboard, transactions, trust, voice

# Ensure database tables exist when the app starts.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Khata AI API", version="0.1.0")

# Allow frontend origins from env so local dev and deployed Vercel URLs both work.
raw_origins = os.getenv(
    "ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
)
allowed_origins = [origin.strip() for origin in raw_origins.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message": "Khata AI API is running", "docs": "/docs", "health": "/health"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


app.include_router(customers.router)
app.include_router(transactions.router)
app.include_router(voice.router)
app.include_router(dashboard.router)
app.include_router(trust.router)
