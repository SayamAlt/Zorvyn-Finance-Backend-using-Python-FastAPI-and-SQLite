from fastapi import FastAPI
from app.api.endpoints import auth, transactions, analytics
from app.core.config import settings
from app.db.database import engine, Base
from app.models import user, transaction # Import models for metadata

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.PROJECT_NAME)

app.include_router(auth.router, prefix="/api")
app.include_router(transactions.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")

@app.get("/")
def root():
    return {"message": "Welcome to Zorvyn Finance API", "docs": "/docs"}
