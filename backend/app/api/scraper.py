from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime
import asyncio

from app.services.scraper import scraper_manager

router = APIRouter()


class ScrapeRequest(BaseModel):
    title: Optional[str] = None
    region: Optional[str] = None
    brand: Optional[str] = None
    keywords: Optional[List[str]] = []
    platforms: List[str] = ["liepin", "boss", "zhilian", "maimai"]
    max_count: int = 100


class CookieUpdate(BaseModel):
    platform: str
    cookie: str


class ScraperConfig(BaseModel):
    min_interval: int = 3000
    max_requests_per_minute: int = 20


scrape_tasks = {}
scraping_status = {}


@router.post("/scrape")
async def start_scrape(request: ScrapeRequest, background_tasks: BackgroundTasks):
    task_id = f"scrape_{datetime.now().timestamp()}"
    
    keywords = {
        "title": request.title,
        "region": request.region,
        "brand": request.brand,
        "keywords": request.keywords
    }
    
    scraping_status[task_id] = {
        "status": "running",
        "progress": 0,
        "platforms": request.platforms,
        "started_at": datetime.now().isoformat()
    }
    
    async def run_scrape():
        try:
            results = {}
            total_platforms = len(request.platforms)
            
            for i, platform in enumerate(request.platforms):
                result = await scraper_manager.scrape_single(platform, keywords, request.max_count)
                results[platform] = result
                scraping_status[task_id]["progress"] = int((i + 1) / total_platforms * 100)
            
            scraping_status[task_id]["status"] = "completed"
            scraping_status[task_id]["results"] = results
            scraping_status[task_id]["completed_at"] = datetime.now().isoformat()
            
        except Exception as e:
            scraping_status[task_id]["status"] = "failed"
            scraping_status[task_id]["error"] = str(e)
    
    background_tasks.add_task(run_scrape)
    
    return {
        "task_id": task_id,
        "status": "started",
        "message": "采集任务已启动"
    }


@router.get("/scrape/{task_id}")
async def get_scrape_status(task_id: str):
    if task_id not in scraping_status:
        raise HTTPException(status_code=404, detail="任务不存在或已过期")
    
    return scraping_status[task_id]


@router.post("/scrape/{task_id}/stop")
async def stop_scrape(task_id: str):
    if task_id not in scraping_status:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    scraping_status[task_id]["status"] = "stopped"
    
    for platform, scraper in scraper_manager.scrapers.items():
        scraper.stop()
    
    return {"message": "任务已停止"}


@router.put("/cookies")
async def update_cookie(config: CookieUpdate):
    if config.platform not in ["liepin", "boss", "zhilian", "51job", "maimai"]:
        raise HTTPException(status_code=400, detail="不支持的平台")
    
    scraper_manager.set_cookie(config.platform, config.cookie)
    
    return {"message": "Cookie已更新", "platform": config.platform}


@router.get("/cookies/{platform}")
async def get_cookie(platform: str):
    cookie = scraper_manager.config.cookie_pool.get(platform)
    
    if not cookie:
        cookie_file = scraper_manager.cookies_dir / f"{platform}.json"
        if cookie_file.exists():
            import json
            with open(cookie_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                cookie = data.get("cookie")
    
    return {
        "platform": platform,
        "has_cookie": bool(cookie),
        "cookie": cookie or ""
    }


@router.put("/config")
async def update_config(config: ScraperConfig):
    scraper_manager.config.min_interval = config.min_interval
    scraper_manager.config.max_requests_per_minute = config.max_requests_per_minute
    
    return {
        "message": "配置已更新",
        "config": {
            "min_interval": config.min_interval,
            "max_requests_per_minute": config.max_requests_per_minute
        }
    }


@router.get("/config")
async def get_config():
    return {
        "config": {
            "min_interval": scraper_manager.config.min_interval,
            "max_requests_per_minute": scraper_manager.config.max_requests_per_minute,
            "available_platforms": list(scraper_manager.scrapers.keys())
        }
    }


@router.post("/import")
async def import_candidates(candidates: List[Dict], db=None):
    from app.core.database import Candidate, get_db
    from sqlalchemy import select
    
    imported_count = 0
    
    async for session in get_db():
        try:
            for candidate_data in candidates:
                candidate = Candidate(
                    name=candidate_data.get("name", "未知"),
                    phone=candidate_data.get("phone"),
                    email=candidate_data.get("email"),
                    current_title=candidate_data.get("current_title"),
                    current_company=candidate_data.get("current_company"),
                    current_region=candidate_data.get("current_region"),
                    total_experience_years=candidate_data.get("total_experience_years"),
                    source=candidate_data.get("source", "scraper"),
                    source_url=candidate_data.get("source_url"),
                    imported_at=datetime.now()
                )
                session.add(candidate)
                imported_count += 1
            
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise HTTPException(status_code=500, detail=f"导入失败: {str(e)}")
    
    return {
        "message": "导入成功",
        "count": imported_count
    }
