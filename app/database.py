from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .config import settings

# For SQLite, we need to allow multithreading
connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    settings.DATABASE_URL, 
    connect_args=connect_args
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def ensure_sqlite_schema() -> None:
    """
    Add newly introduced columns for existing SQLite databases without Alembic.
    This keeps local dev instances compatible after model updates.
    """
    if not settings.DATABASE_URL.startswith("sqlite"):
        return

    with engine.begin() as conn:
        table_exists = conn.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name='sessions'")
        ).first()
        if not table_exists:
            return

        existing_columns = {
            row[1]
            for row in conn.execute(text("PRAGMA table_info(sessions)")).fetchall()
        }

        required_columns = {
            "files": "ALTER TABLE sessions ADD COLUMN files JSON",
            "file_count": "ALTER TABLE sessions ADD COLUMN file_count INTEGER DEFAULT 1",
            "merged_shape": "ALTER TABLE sessions ADD COLUMN merged_shape JSON",
            "merge_strategy": "ALTER TABLE sessions ADD COLUMN merge_strategy VARCHAR DEFAULT 'concat'",
        }

        for column_name, ddl in required_columns.items():
            if column_name not in existing_columns:
                try:
                    conn.execute(text(ddl))
                except OperationalError as exc:
                    # Uvicorn reload can run startup concurrently; ignore duplicate-column races.
                    if "duplicate column name" not in str(exc).lower():
                        raise

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
