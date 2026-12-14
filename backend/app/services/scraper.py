import asyncio
import httpx
import json
import re
from typing import List, Dict, Optional, Callable
from datetime import datetime
from pathlib import Path
import os


class AntiCrawlerConfig:
    def __init__(self):
        self.min_interval = 3000
        self.max_requests_per_minute = 20
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
        ]
        self.cookie_pool = {}
        self.proxy_pool = []


class BaseScraper:
    def __init__(self, platform_name: str, config: Optional[AntiCrawlerConfig] = None):
        self.platform_name = platform_name
        self.config = config or AntiCrawlerConfig()
        self.last_request_time = 0
        self.request_count = 0
        self.is_running = False
        self.progress_callback: Optional[Callable] = None

    async def wait_for_rate_limit(self):
        current_time = asyncio.get_event_loop().time() * 1000
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.config.min_interval:
            await asyncio.sleep((self.config.min_interval - time_since_last) / 1000)
        
        self.last_request_time = asyncio.get_event_loop().time() * 1000
        self.request_count += 1
        
        if self.request_count >= self.config.max_requests_per_minute:
            await asyncio.sleep(60)
            self.request_count = 0

    def get_headers(self) -> Dict:
        import random
        return {
            "User-Agent": random.choice(self.config.user_agents),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }

    async def fetch(self, url: str, session: httpx.AsyncClient) -> Optional[str]:
        await self.wait_for_rate_limit()
        
        headers = self.get_headers()
        if self.config.cookie_pool.get(self.platform_name):
            headers["Cookie"] = self.config.cookie_pool[self.platform_name]
        
        try:
            response = await session.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            return response.text
        except Exception as e:
            print(f"[{self.platform_name}] 请求失败: {e}")
            return None

    async def scrape(self, keywords: Dict, max_count: int = 100) -> List[Dict]:
        raise NotImplementedError

    def parse_candidate(self, html: str) -> List[Dict]:
        raise NotImplementedError

    def stop(self):
        self.is_running = False


class LiepinScraper(BaseScraper):
    def __init__(self, config: Optional[AntiCrawlerConfig] = None):
        super().__init__("猎聘", config)
        self.base_url = "https://www.liepin.com"
        self.search_url = "https://www.liepin.com/sojob/"
        
    async def scrape(self, keywords: Dict, max_count: int = 100) -> List[Dict]:
        self.is_running = True
        candidates = []
        
        async with httpx.AsyncClient() as session:
            search_keyword = keywords.get("title", "") + " " + keywords.get("region", "")
            url = f"{self.search_url}?keyword={search_keyword}"
            
            html = await self.fetch(url, session)
            if html:
                candidates = self.parse_candidate(html)
        
        return candidates[:max_count]

    def parse_candidate(self, html: str) -> List[Dict]:
        candidates = []
        
        name_pattern = r'<a[^>]*class="[^"]*name[^"]*"[^>]*>([^<]+)</a>'
        title_pattern = r'<a[^>]*class="[^"]*title[^"]*"[^>]*>([^<]+)</a>'
        company_pattern = r'<a[^>]*class="[^"]*company[^"]*"[^>]*>([^<]+)</a>'
        
        names = re.findall(name_pattern, html)
        titles = re.findall(title_pattern, html)
        companies = re.findall(company_pattern, html)
        
        for i in range(min(len(names), len(titles), len(companies))):
            candidates.append({
                "name": names[i].strip(),
                "current_title": titles[i].strip(),
                "current_company": companies[i].strip(),
                "source": "liepin",
                "scraped_at": datetime.now().isoformat()
            })
        
        return candidates


class BossScraper(BaseScraper):
    def __init__(self, config: Optional[AntiCrawlerConfig] = None):
        super().__init__("Boss直聘", config)
        self.base_url = "https://www.zhipin.com"
        self.search_url = "https://www.zhipin.com/web/geek/job"
        
    async def scrape(self, keywords: Dict, max_count: int = 100) -> List[Dict]:
        self.is_running = True
        candidates = []
        
        async with httpx.AsyncClient() as session:
            search_keyword = keywords.get("title", "") + " " + keywords.get("region", "")
            url = f"{self.search_url}?query={search_keyword}"
            
            html = await self.fetch(url, session)
            if html:
                candidates = self.parse_candidate(html)
        
        return candidates[:max_count]

    def parse_candidate(self, html: str) -> List[Dict]:
        candidates = []
        
        pattern = r'<div class="info-box">.*?<a[^>]*>([^<]+)</a>.*?<span class="job-title[^"]*">([^<]+)</span>.*?<span class="company[^"]*">([^<]+)</span>'
        matches = re.findall(pattern, html, re.DOTALL)
        
        for name, title, company in matches:
            candidates.append({
                "name": name.strip(),
                "current_title": title.strip(),
                "current_company": company.strip(),
                "source": "boss",
                "scraped_at": datetime.now().isoformat()
            })
        
        return candidates


class ZhilianScraper(BaseScraper):
    def __init__(self, config: Optional[AntiCrawlerConfig] = None):
        super().__init__("智联招聘", config)
        self.base_url = "https://www.zhaopin.com"
        self.search_url = "https://sou.zhaopin.com/"
        
    async def scrape(self, keywords: Dict, max_count: int = 100) -> List[Dict]:
        self.is_running = True
        candidates = []
        
        async with httpx.AsyncClient() as session:
            search_keyword = keywords.get("title", "") + " " + keywords.get("region", "")
            url = f"{self.search_url}?jl={keywords.get('region', '')}&kw={keywords.get('title', '')}"
            
            html = await self.fetch(url, session)
            if html:
                candidates = self.parse_candidate(html)
        
        return candidates[:max_count]

    def parse_candidate(self, html: str) -> List[Dict]:
        candidates = []
        
        name_pattern = r'<a[^>]*class="[^"]*user-name[^"]*"[^>]*>([^<]+)</a>'
        title_pattern = r'<a[^>]*class="[^"]*position-name[^"]*"[^>]*>([^<]+)</a>'
        company_pattern = r'<a[^>]*class="[^"]*company-name[^"]*"[^>]*>([^<]+)</a>'
        
        names = re.findall(name_pattern, html)
        titles = re.findall(title_pattern, html)
        companies = re.findall(company_pattern, html)
        
        for i in range(min(len(names), len(titles), len(companies))):
            candidates.append({
                "name": names[i].strip(),
                "current_title": titles[i].strip(),
                "current_company": companies[i].strip(),
                "source": "zhilian",
                "scraped_at": datetime.now().isoformat()
            })
        
        return candidates


class MaimaiScraper(BaseScraper):
    def __init__(self, config: Optional[AntiCrawlerConfig] = None):
        super().__init__("脉脉", config)
        self.base_url = "https://maimai.cn"
        self.search_url = "https://maimai.cn/web/feed_detail"
        
    async def scrape(self, keywords: Dict, max_count: int = 100) -> List[Dict]:
        self.is_running = True
        candidates = []
        
        async with httpx.AsyncClient() as session:
            search_keyword = keywords.get("title", "") + " " + keywords.get("region", "")
            url = f"{self.search_url}?query={search_keyword}"
            
            headers = self.get_headers()
            headers["Referer"] = "https://maimai.cn/"
            
            html = await self.fetch(url, session)
            if html:
                candidates = self.parse_candidate(html)
        
        return candidates[:max_count]

    def parse_candidate(self, html: str) -> List[Dict]:
        candidates = []
        
        pattern = r'<div class="[^"]*card[^"]*">.*?<h4[^>]*>([^<]+)</h4>.*?<span[^>]*class="[^"]*title[^"]*"[^>]*>([^<]+)</span>.*?<span[^>]*class="[^"]*company[^"]*"[^>]*>([^<]+)</span>'
        matches = re.findall(pattern, html, re.DOTALL)
        
        for name, title, company in matches:
            candidates.append({
                "name": name.strip(),
                "current_title": title.strip(),
                "current_company": company.strip(),
                "source": "maimai",
                "scraped_at": datetime.now().isoformat()
            })
        
        return candidates


class ScraperManager:
    def __init__(self):
        self.config = AntiCrawlerConfig()
        self.scrapers = {
            "liepin": LiepinScraper(self.config),
            "boss": BossScraper(self.config),
            "zhilian": ZhilianScraper(self.config),
            "maimai": MaimaiScraper(self.config),
        }
        self.cookies_dir = Path(__file__).parent.parent.parent / "data" / "cookies"
        self.cookies_dir.mkdir(parents=True, exist_ok=True)

    def set_cookie(self, platform: str, cookie: str):
        self.config.cookie_pool[platform] = cookie
        cookie_file = self.cookies_dir / f"{platform}.json"
        with open(cookie_file, 'w', encoding='utf-8') as f:
            json.dump({"cookie": cookie, "updated_at": datetime.now().isoformat()}, f)

    def load_cookies(self):
        for platform in self.config.cookie_pool:
            cookie_file = self.cookies_dir / f"{platform}.json"
            if cookie_file.exists():
                with open(cookie_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.config.cookie_pool[platform] = data.get("cookie", "")

    async def scrape_all(self, keywords: Dict, platforms: List[str], max_count: int = 100) -> Dict:
        results = {}
        
        for platform in platforms:
            if platform in self.scrapers:
                scraper = self.scrapers[platform]
                try:
                    candidates = await scraper.scrape(keywords, max_count)
                    results[platform] = {
                        "count": len(candidates),
                        "candidates": candidates
                    }
                except Exception as e:
                    results[platform] = {
                        "count": 0,
                        "candidates": [],
                        "error": str(e)
                    }
        
        return results

    async def scrape_single(self, platform: str, keywords: Dict, max_count: int = 100) -> Dict:
        if platform not in self.scrapers:
            return {"count": 0, "candidates": [], "error": "不支持的平台"}
        
        scraper = self.scrapers[platform]
        try:
            candidates = await scraper.scrape(keywords, max_count)
            return {
                "count": len(candidates),
                "candidates": candidates,
                "platform": platform
            }
        except Exception as e:
            return {"count": 0, "candidates": [], "error": str(e)}


scraper_manager = ScraperManager()
