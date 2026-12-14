from typing import List, Optional, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_
import re

from app.core.database import Candidate
from app.services.embedding import embedding_service
from app.services.title_mapping import title_mapping_library


class SearchResult:
    def __init__(self, candidate: Candidate, match_score: float, matched_keywords: List[str],
                 unmatched_conditions: List[str]):
        self.id = candidate.id
        self.name = candidate.name
        self.current_title = candidate.current_title
        self.current_company = candidate.current_company
        self.current_region = candidate.current_region
        self.total_experience_years = candidate.total_experience_years
        self.match_score = match_score
        self.matched_keywords = matched_keywords
        self.unmatched_conditions = unmatched_conditions
        self.source = candidate.source
        self.imported_at = candidate.imported_at.strftime("%Y-%m-%d %H:%M") if candidate.imported_at else ""


async def search_candidates(rules, db: AsyncSession, limit: int = 20, offset: int = 0) -> List[SearchResult]:
    query = select(Candidate).where(Candidate.status == "active")

    title_keywords = set()
    if rules.title:
        expanded = title_mapping_library.expand_keywords(rules.title, levels=2)
        title_keywords = expanded
        title_conditions = [Candidate.current_title.contains(kw) for kw in expanded]
        if title_conditions:
            query = query.where(or_(*title_conditions))

    if rules.region:
        region_keywords = [rules.region]
        for province in title_mapping_library.regions.get(rules.region, []):
            region_keywords.append(province)
        region_conditions = [Candidate.current_region.contains(kw) for kw in region_keywords]
        if region_conditions:
            query = query.where(or_(*region_conditions))

    if rules.experience_years:
        query = query.where(Candidate.total_experience_years >= rules.experience_years)

    if rules.require_team_experience:
        query = query.where(Candidate.experiences.contains("团队"))

    result = await db.execute(query.offset(offset).limit(limit * 3))
    candidates = result.scalars().all()

    scored_candidates = []
    for candidate in candidates:
        score, matched, unmatched = calculate_match_score(candidate, rules, title_keywords)
        if score > 0:
            scored_candidates.append(SearchResult(candidate, score, matched, unmatched))

    scored_candidates.sort(key=lambda x: x.match_score, reverse=True)

    return scored_candidates[:limit]


def calculate_match_score(candidate: Candidate, rules, title_keywords: set) -> tuple:
    score = 0.0
    matched_keywords = []
    unmatched_conditions = []

    if rules.title and title_keywords:
        title_score = 0
        candidate_title = candidate.current_title or ""
        for kw in title_keywords:
            if kw.lower() in candidate_title.lower():
                title_score = 40
                matched_keywords.append(f"Title: {kw}")
                break
        if title_score == 0:
            unmatched_conditions.append(f"Title: {rules.title}")
        score += title_score

    if rules.region:
        region_score = 0
        candidate_region = candidate.current_region or ""
        for province in title_mapping_library.regions.get(rules.region, []):
            if province in candidate_region or candidate_region in province:
                region_score = 20
                matched_keywords.append(f"Region: {rules.region}")
                break
        if region_score == 0:
            unmatched_conditions.append(f"Region: {rules.region}")
        score += region_score

    if rules.brand:
        brand_score = 0
        candidate_company = candidate.current_company or ""
        brands = title_mapping_library.brand_categories.get(rules.brand, [])
        for brand in brands:
            if brand in candidate_company:
                brand_score = 25
                matched_keywords.append(f"Brand: {brand}")
                break
        if brand_score == 0 and rules.brand:
            unmatched_conditions.append(f"Brand: {rules.brand}")
        score += brand_score

    if rules.experience_years:
        exp_score = 0
        if candidate.total_experience_years and candidate.total_experience_years >= rules.experience_years:
            exp_score = 15
            matched_keywords.append(f"Experience: {candidate.total_experience_years} years")
        else:
            unmatched_conditions.append(f"Experience: {rules.experience_years}+ years")
        score += exp_score

    if rules.keywords:
        full_text = build_candidate_text(candidate)
        kw_score = 0
        for kw in rules.keywords:
            if kw.lower() in full_text.lower():
                kw_score += 5
                matched_keywords.append(f"Keyword: {kw}")
        score += min(kw_score, 10)

    return score, matched_keywords, unmatched_conditions


def build_candidate_text(candidate: Candidate) -> str:
    parts = [
        candidate.name or "",
        candidate.current_title or "",
        candidate.current_company or "",
        candidate.current_region or "",
        candidate.education_summary or "",
    ]

    if candidate.experiences:
        for exp in candidate.experiences:
            if isinstance(exp, dict):
                parts.append(exp.get("company", ""))
                parts.append(exp.get("title", ""))
                parts.append(exp.get("description", ""))
            else:
                parts.append(str(exp))

    if candidate.skills:
        parts.extend(candidate.skills)

    return " ".join(parts)


async def find_similar_candidates(candidate: Candidate, db: AsyncSession, limit: int = 10) -> List[Dict]:
    query_text = build_candidate_text(candidate)

    results = embedding_service.search(query_text, limit=limit + 1)

    similar = []
    for r in results:
        if r["id"] != str(candidate.id):
            similar.append({
                "id": r["id"],
                "metadata": r["metadata"],
                "score": 1 - r.get("distance", 0) if r.get("distance") else 0.8
            })

    return similar[:limit]
