from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean, JSON, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from datetime import datetime
import os

from app.core.config import settings

Base = declarative_base()


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20))
    email = Column(String(100))
    current_title = Column(String(200))
    current_company = Column(String(200))
    current_region = Column(String(100))
    total_experience_years = Column(Integer)
    education_summary = Column(Text)

    experiences = Column(JSON, default=list)
    education = Column(JSON, default=list)
    skills = Column(JSON, default=list)
    projects = Column(JSON, default=list)

    vector_id = Column(String(100))

    source = Column(String(50))
    source_url = Column(Text)
    original_file = Column(String(500))
    imported_at = Column(DateTime, default=datetime.now)
    last_updated = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    status = Column(String(20), default="active")
    tags = Column(JSON, default=list)
    notes = Column(Text)

    needs_review = Column(Boolean, default=False)
    review_notes = Column(Text)


class MappingRule(Base):
    __tablename__ = "mapping_rules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    rules = Column(JSON, nullable=False)

    use_count = Column(Integer, default=0)
    last_used_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class SearchHistory(Base):
    __tablename__ = "search_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    query_text = Column(Text)
    rules = Column(JSON)
    results_count = Column(Integer)
    top_results = Column(JSON)
    created_at = Column(DateTime, default=datetime.now)


_engine = None
_SessionLocal = None


def get_engine():
    global _engine
    if _engine is None:
        # 确保数据目录存在
        os.makedirs(os.path.dirname(settings.DATABASE_URL.replace("sqlite+aiosqlite:///", "")), exist_ok=True)
        _engine = create_async_engine(settings.DATABASE_URL, echo=settings.DEBUG)
    return _engine


def get_session():
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = async_sessionmaker(
            bind=get_engine(),
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        )
    return _SessionLocal


async def init_database():
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db():
    SessionLocal = get_session()
    async with SessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
