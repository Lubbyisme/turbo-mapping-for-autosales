from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import os
import aiofiles
from datetime import datetime

from app.core.database import get_db, Candidate
from app.core.config import settings
from app.services.parser import ResumeParser
from app.services.excel import export_to_excel

router = APIRouter()

ALLOWED_EXTENSIONS = ["pdf", "docx", "doc", "txt"]


@router.post("/resume")
async def upload_resume(
        file: UploadFile = File(...),
        db: AsyncSession = Depends(get_db)
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="未获取到文件名")

    content = await file.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="文件内容为空")
    if len(content) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=400, detail="文件大小超过限制(10MB)")

    ext = file.filename.split(".")[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"不支持的文件格式: {ext}")
    if ext == "doc":
        raise HTTPException(status_code=400, detail="暂不支持 .doc，请另存为 .docx 或 PDF 后上传")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{file.filename}"
    filepath = os.path.join(settings.UPLOAD_DIR, filename)

    async with aiofiles.open(filepath, "wb") as f:
        await f.write(content)

    parser = ResumeParser()
    try:
        parsed_data = await parser.parse_file(filepath, ext)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"解析失败: {str(e)}")

    candidate_data = {
        "name": parsed_data.get("name") or "未知",
        "phone": parsed_data.get("phone"),
        "email": parsed_data.get("email"),
        "current_title": parsed_data.get("title"),
        "current_company": parsed_data.get("company"),
        "current_region": parsed_data.get("region"),
        "total_experience_years": parsed_data.get("experience_years"),
        "education_summary": parsed_data.get("education_summary"),
        "experiences": parsed_data.get("experiences", []),
        "education": parsed_data.get("education", []),
        "skills": parsed_data.get("skills", []),
        "projects": parsed_data.get("projects", []),
        "source": "file_upload",
        "original_file": filename,
        "needs_review": parsed_data.get("confidence", 1.0) < 0.7
    }

    candidate = Candidate(**candidate_data)
    db.add(candidate)
    await db.commit()
    await db.refresh(candidate)

    return {
        "id": candidate.id,
        "name": candidate.name,
        "status": "success",
        "parsed": parsed_data,
        "needs_review": candidate.needs_review
    }


@router.post("/resume/batch")
async def batch_upload_resumes(
        files: List[UploadFile] = File(...),
        db: AsyncSession = Depends(get_db)
):
    results = []
    parser = ResumeParser()

    for file in files:
        try:
            ext = file.filename.split(".")[-1].lower()
            allowed = ["pdf", "docx", "doc", "txt"]
            if ext not in allowed:
                results.append({
                    "filename": file.filename,
                    "status": "error",
                    "message": f"不支持的格式: {ext}"
                })
                continue

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{timestamp}_{file.filename}"
            filepath = os.path.join(settings.UPLOAD_DIR, filename)

            async with aiofiles.open(filepath, "wb") as f:
                content = await file.read()
                await f.write(content)

            parsed_data = await parser.parse_file(filepath, ext)

            candidate_data = {
                "name": parsed_data.get("name", "未知"),
                "phone": parsed_data.get("phone"),
                "email": parsed_data.get("email"),
                "current_title": parsed_data.get("title"),
                "current_company": parsed_data.get("company"),
                "current_region": parsed_data.get("region"),
                "total_experience_years": parsed_data.get("experience_years"),
                "education_summary": parsed_data.get("education_summary"),
                "experiences": parsed_data.get("experiences", []),
                "education": parsed_data.get("education", []),
                "skills": parsed_data.get("skills", []),
                "projects": parsed_data.get("projects", []),
                "source": "file_upload",
                "original_file": filename,
                "needs_review": parsed_data.get("confidence", 1.0) < 0.7
            }

            candidate = Candidate(**candidate_data)
            db.add(candidate)
            results.append({"filename": file.filename, "status": "success", "id": candidate.id})

        except Exception as e:
            results.append({"filename": file.filename, "status": "error", "message": str(e)})

    await db.commit()
    return {"results": results, "total": len(files), "success": len([r for r in results if r["status"] == "success"])}


@router.get("/export/excel")
async def export_candidates(
        candidate_ids: str = None,
        status: str = None,
        db: AsyncSession = Depends(get_db)
):
    query = select(Candidate)

    if candidate_ids:
        ids = [int(x) for x in candidate_ids.split(",")]
        query = query.where(Candidate.id.in_(ids))
    if status:
        query = query.where(Candidate.status == status)

    result = await db.execute(query)
    candidates = result.scalars().all()

    if not candidates:
        raise HTTPException(status_code=404, detail="没有找到符合条件的候选人")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"candidates_export_{timestamp}.xlsx"
    filepath = os.path.join(settings.EXPORT_DIR, filename)

    await export_to_excel(candidates, filepath)

    return {
        "status": "success",
        "filename": filename,
        "path": filepath,
        "count": len(candidates)
    }
