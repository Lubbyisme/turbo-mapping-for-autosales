from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
import uvicorn
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.api import candidates, search, mapping, upload, scraper
from app.core.config import settings
from app.core.database import init_database

app = FastAPI(
    title="简历RMS专家 - 猎头版 API",
    description="汽车与消费电子领域候选人智能搜索与匹配系统",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(candidates.router, prefix="/api/candidates", tags=["候选人管理"])
app.include_router(search.router, prefix="/api/search", tags=["搜索匹配"])
app.include_router(mapping.router, prefix="/api/mapping", tags=["Mapping规则"])
app.include_router(upload.router, prefix="/api/upload", tags=["文件上传"])
app.include_router(scraper.router, prefix="/api/scraper", tags=["数据采集"])

# 托管前端页面：访问 http://localhost:8000/app 即可打开管理后台（同源，无 CORS 问题）
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")
if os.path.isdir(FRONTEND_DIR):
    app.mount("/app", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")


@app.on_event("startup")
async def startup_event():
    print("🚀 简历RMS专家服务启动中...")
    await init_database()
    print("✅ 数据库初始化完成")
    print("✅ 服务已就绪")


@app.get("/")
async def root():
    # 直接跳转到前端管理后台
    return RedirectResponse(url="/app/")


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
