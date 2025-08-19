from fastapi import FastAPI
from db import Base, engine
from routes import analyze

app = FastAPI(title="Food Analyzer", version="1.0")

# Create tables at startup (simple bootstrap; for prod use Alembic)
Base.metadata.create_all(bind=engine)

# Routers
app.include_router(analyze.router, prefix="/api", tags=["Analyze"])
