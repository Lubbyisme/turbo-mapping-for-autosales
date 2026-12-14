from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, update
from sqlalchemy.orm import selectinload
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from app.core.database import get_db, Candidate

router = APIRouter()


class CandidateCreate(BaseModel):
    name: str
    phone: Optional[str] = None
    email: Optional[str] = None
    current_title: Optional[str] = None
    current_company: Optional[str] = None
    current_region: Optional[str] = None
    total_experience_years: Optional[int] = None
    education_summary: Optional[str] = None
    experiences: Optional[List[dict]] = []
    education: Optional[List[dict]] = []
    skills: Optional[List[str]] = []
    projects: Optional[List[dict]] = []
    source: Optional[str] = None
    source_url: Optional[str] = None
    original_file: Optional[str] = None
    tags: Optional[List[str]] = []
    notes: Optional[str] = None


class CandidateUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    current_title: Optional[str] = None
    current_company: Optional[str] = None
    current_region: Optional[str] = None
    total_experience_years: Optional[int] = None
    education_summary: Optional[str] = None
    experiences: Optional[List[dict]] = None
    education: Optional[List[dict]] = None
    skills: Optional[List[str]] = None
    projects: Optional[List[dict]] = None
    status: Optional[str] = None
    tags: Optional[List[str]] = None
    notes: Optional[str] = None


class CandidateResponse(BaseModel):
    id: int
    name: str
    phone: Optional[str]
    email: Optional[str]
    current_title: Optional[str]
    current_company: Optional[str]
    current_region: Optional[str]
    total_experience_years: Optional[int]
    education_summary: Optional[str]
    experiences: List[dict]
    education: List[dict]
    skills: List[str]
    projects: List[dict]
    source: Optional[str]
    source_url: Optional[str]
    original_file: Optional[str]
    imported_at: datetime
    last_updated: datetime
    status: str
    tags: List[str]
    notes: Optional[str]
    needs_review: bool

    class Config:
        from_attributes = True


@router.post("/", response_model=CandidateResponse, status_code=status.HTTP_201_CREATED)
async def create_candidate(candidate: CandidateCreate, db: AsyncSession = Depends(get_db)):
    db_candidate = Candidate(**candidate.model_dump())
    db.add(db_candidate)
    await db.commit()
    await db.refresh(db_candidate)
    return db_candidate


@router.get("/", response_model=List[CandidateResponse])
async def list_candidates(
        skip: int = 0,
        limit: int = 50,
        status: Optional[str] = None,
        source: Optional[str] = None,
        db: AsyncSession = Depends(get_db)
):
    query = select(Candidate)
    if status:
        query = query.where(Candidate.status == status)
    if source:
        query = query.where(Candidate.source == source)
    query = query.order_by(Candidate.imported_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{candidate_id}", response_model=CandidateResponse)
async def get_candidate(candidate_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Candidate).where(Candidate.id == candidate_id))
    candidate = result.scalar_one_or_none()
    if not candidate:
        raise HTTPException(status_code=404, detail="候选人未找到")
    return candidate


@router.put("/{candidate_id}", response_model=CandidateResponse)
async def update_candidate(
        candidate_id: int,
        candidate_update: CandidateUpdate,
        db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Candidate).where(Candidate.id == candidate_id))
    db_candidate = result.scalar_one_or_none()
    if not db_candidate:
        raise HTTPException(status_code=404, detail="候选人未找到")

    update_data = candidate_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_candidate, key, value)

    db_candidate.last_updated = datetime.now()
    await db.commit()
    await db.refresh(db_candidate)
    return db_candidate


@router.delete("/{candidate_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_candidate(candidate_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Candidate).where(Candidate.id == candidate_id))
    candidate = result.scalar_one_or_none()
    if not candidate:
        raise HTTPException(status_code=404, detail="候选人未找到")
    await db.delete(candidate)
    await db.commit()


@router.post("/batch", status_code=status.HTTP_201_CREATED)
async def batch_import_candidates(
        candidates_data: List[CandidateCreate],
        db: AsyncSession = Depends(get_db)
):
    db_candidates = [Candidate(**c.model_dump()) for c in candidates_data]
    db.add_all(db_candidates)
    await db.commit()
    return {"imported": len(db_candidates), "status": "success"}


@router.get("/stats/count")
async def get_candidates_count(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Candidate))
    all_candidates = result.scalars().all()
    return {
        "total": len(all_candidates),
        "active": len([c for c in all_candidates if c.status == "active"]),
        "contacted": len([c for c in all_candidates if c.status == "contacted"]),
        "interviewing": len([c for c in all_candidates if c.status == "interviewing"]),
        "hired": len([c for c in all_candidates if c.status == "hired"]),
        "rejected": len([c for c in all_candidates if c.status == "rejected"])
    }
