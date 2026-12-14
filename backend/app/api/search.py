from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from typing import List, Optional
from pydantic import BaseModel

from app.core.database import get_db, Candidate, SearchHistory
from app.services.matcher import search_candidates

router = APIRouter()


class SearchRule(BaseModel):
    title: Optional[str] = None
    region: Optional[str] = None
    brand: Optional[str] = None
    function: Optional[str] = None
    experience_years: Optional[int] = None
    education: Optional[str] = None
    sales_model: Optional[List[str]] = []
    vehicle_type: Optional[List[str]] = []
    brand_attribute: Optional[List[str]] = []
    keywords: Optional[List[str]] = []
    require_team_experience: Optional[bool] = False


class SearchRequest(BaseModel):
    rules: SearchRule
    limit: int = 20
    offset: int = 0


class SearchResult(BaseModel):
    id: int
    name: str
    current_title: Optional[str]
    current_company: Optional[str]
    current_region: Optional[str]
    total_experience_years: Optional[int]
    match_score: float
    matched_keywords: List[str]
    unmatched_conditions: List[str]
    source: Optional[str]
    imported_at: str


class SearchResponse(BaseModel):
    total: int
    results: List[SearchResult]
    query_time: float


@router.post("/", response_model=SearchResponse)
async def search(
        request: SearchRequest,
        db: AsyncSession = Depends(get_db)
):
    import time
    start_time = time.time()

    results = await search_candidates(request.rules, db, request.limit, request.offset)

    query_time = time.time() - start_time

    history = SearchHistory(
        rules=request.rules.model_dump(),
        results_count=len(results),
        top_results=[{"id": r.id, "name": r.name, "score": r.match_score} for r in results[:5]]
    )
    db.add(history)
    await db.commit()

    return SearchResponse(
        total=len(results),
        results=results,
        query_time=round(query_time, 3)
    )


@router.get("/similar/{candidate_id}")
async def find_similar(
        candidate_id: int,
        limit: int = 10,
        db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Candidate).where(Candidate.id == candidate_id))
    candidate = result.scalar_one_or_none()
    if not candidate:
        raise HTTPException(status_code=404, detail="候选人未找到")

    from app.services.matcher import find_similar_candidates
    similar = await find_similar_candidates(candidate, db, limit)
    return similar


@router.get("/history")
async def get_search_history(
        limit: int = 20,
        db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(SearchHistory).order_by(SearchHistory.created_at.desc()).limit(limit)
    )
    return result.scalars().all()
