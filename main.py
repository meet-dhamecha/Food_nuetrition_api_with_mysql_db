from fastapi import FastAPI
from db import Base, engine
from routes import analyze
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Food Analyzer", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for simplicity; adjust in production
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
)

# Create tables at startup (simple bootstrap; for prod use Alembic)
Base.metadata.create_all(bind=engine)

# Routers
app.include_router(analyze.router, prefix="/api", tags=["Analyze"])
