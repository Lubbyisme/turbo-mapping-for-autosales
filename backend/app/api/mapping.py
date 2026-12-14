from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from app.core.database import get_db, MappingRule
from app.services.title_mapping import title_mapping_library

router = APIRouter()


class TitleExpandRequest(BaseModel):
    title: str
    levels: int = 1


class TitleExpandResponse(BaseModel):
    original: str
    expanded: List[str]
    synonyms: List[str]
    english: List[str]
    path_to_same: List[str]
    path_to_middle: List[str]
    path_to_executive: List[str]
    function_category: str


class MappingRuleCreate(BaseModel):
    name: str
    description: Optional[str] = None
    rules: dict


@router.get("/titles")
async def get_all_titles():
    return {
        "titles": list(title_mapping_library.title_mappings.keys()),
        "categories": {
            "front": ["区域销售经理", "渠道经理", "大客户销售经理", "城市经理"],
            "middle": ["市场经理", "品牌经理", "数字营销经理"],
            "back": ["大区总监", "全国销售负责人", "市场总监"],
            "executive": ["副总裁", "销售副总裁"]
        }
    }


@router.post("/expand", response_model=TitleExpandResponse)
async def expand_title(request: TitleExpandRequest):
    mapping = title_mapping_library.get_title_mapping(request.title)
    if not mapping:
        raise HTTPException(status_code=404, detail="未找到该Title的映射")

    expanded = title_mapping_library.expand_keywords(request.title, request.levels)

    return TitleExpandResponse(
        original=request.title,
        expanded=expanded,
        synonyms=mapping.get("synonyms", []),
        english=mapping.get("english", []),
        path_to_same=mapping.get("path_to_same", []),
        path_to_middle=mapping.get("path_to_middle", []),
        path_to_executive=mapping.get("path_to_executive", []),
        function_category=mapping.get("function", "unknown")
    )


@router.get("/titles/{title}")
async def get_title_mapping(title: str):
    mapping = title_mapping_library.get_title_mapping(title)
    if not mapping:
        raise HTTPException(status_code=404, detail="未找到该Title的映射")
    return mapping


@router.get("/regions")
async def get_region_mapping():
    return title_mapping_library.regions


@router.get("/brands")
async def get_brand_mapping():
    return title_mapping_library.brand_categories


@router.post("/rules", status_code=201)
async def create_mapping_rule(
        rule: MappingRuleCreate,
        db: AsyncSession = Depends(get_db)
):
    db_rule = MappingRule(**rule.model_dump())
    db.add(db_rule)
    await db.commit()
    await db.refresh(db_rule)
    return db_rule


@router.get("/rules")
async def list_mapping_rules(
        db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(MappingRule).order_by(MappingRule.use_count.desc())
    )
    return result.scalars().all()


@router.get("/rules/{rule_id}")
async def get_mapping_rule(
        rule_id: int,
        db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(MappingRule).where(MappingRule.id == rule_id)
    )
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=404, detail="规则未找到")
    return rule


@router.put("/rules/{rule_id}/use")
async def use_mapping_rule(
        rule_id: int,
        db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(MappingRule).where(MappingRule.id == rule_id)
    )
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=404, detail="规则未找到")

    rule.use_count += 1
    rule.last_used_at = datetime.now()
    await db.commit()
    return {"success": True, "use_count": rule.use_count}
