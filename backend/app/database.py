from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from app.config import settings

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    from app import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    _migrate(engine)


def _migrate(engine):
    """Additive, idempotent migrations for pre-existing SQLite databases."""
    from sqlalchemy import inspect, text

    inspector = inspect(engine)
    migrations: dict[str, list[tuple[str, str]]] = {
        "psychometric_tests": [
            ("stream_recommendation", "TEXT"),
            ("subject_recommendations", "TEXT"),
        ],
    }
    for table, columns in migrations.items():
        if table not in inspector.get_table_names():
            continue
        existing = {c["name"] for c in inspector.get_columns(table)}
        with engine.begin() as conn:
            for name, coltype in columns:
                if name not in existing:
                    conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {name} {coltype}"))
