import logging
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .database import engine, Base, ensure_sqlite_schema
from .routers import upload, sessions, chat, dashboard, notebook, settings as settings_router

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize database
Base.metadata.create_all(bind=engine)
ensure_sqlite_schema()

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Privacy-first, LLM-orchestrated data intelligence platform."
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check
@app.get("/health")
async def health_check():
    return {
        "status": "healthy", 
        "project": settings.PROJECT_NAME, 
        "version": settings.VERSION,
        "env": settings.ENV
    }

# Include routers
app.include_router(upload.router, prefix="/api", tags=["Upload"])
app.include_router(sessions.router, prefix="/api", tags=["Sessions"])
app.include_router(chat.router, prefix="/api", tags=["Chat"])
app.include_router(dashboard.router, prefix="/api", tags=["Dashboard"])
app.include_router(notebook.router, prefix="/api", tags=["Notebook"])
app.include_router(settings_router.router, prefix="/api", tags=["Settings"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
