from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from typing import List
from datetime import datetime


async def export_to_excel(candidates: List, filepath: str):
    wb = Workbook()
    ws = wb.active
    ws.title = "候选人列表"

    headers = [
        "姓名", "手机", "邮箱", "当前职位", "当前公司",
        "负责区域", "工作年限", "学历", "匹配度",
        "匹配关键词", "未匹配项", "来源平台", "简历链接",
        "导入时间", "状态", "备注"
    ]

    header_fill = PatternFill(start_color="667EEA", end_color="667EEA", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=11)
    header_alignment = Alignment(horizontal="center", vertical="center")

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_alignment

    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin")
    )

    for row_idx, candidate in enumerate(candidates, 2):
        ws.cell(row=row_idx, column=1).value = candidate.name
        ws.cell(row=row_idx, column=2).value = candidate.phone or ""
        ws.cell(row=row_idx, column=3).value = candidate.email or ""
        ws.cell(row=row_idx, column=4).value = candidate.current_title or ""
        ws.cell(row=row_idx, column=5).value = candidate.current_company or ""
        ws.cell(row=row_idx, column=6).value = candidate.current_region or ""
        ws.cell(row=row_idx, column=7).value = candidate.total_experience_years or ""
        ws.cell(row=row_idx, column=8).value = candidate.education_summary or ""
        ws.cell(row=row_idx, column=9).value = ""
        ws.cell(row=row_idx, column=10).value = ""
        ws.cell(row=row_idx, column=11).value = ""
        ws.cell(row=row_idx, column=12).value = candidate.source or ""
        ws.cell(row=row_idx, column=13).value = candidate.source_url or ""
        ws.cell(row=row_idx, column=14).value = candidate.imported_at.strftime("%Y-%m-%d %H:%M") if candidate.imported_at else ""
        ws.cell(row=row_idx, column=15).value = candidate.status or "active"
        ws.cell(row=row_idx, column=16).value = candidate.notes or ""

        for col in range(1, 17):
            cell = ws.cell(row=row_idx, column=col)
            cell.border = thin_border
            cell.alignment = Alignment(vertical="center")

    column_widths = [10, 15, 25, 20, 25, 15, 10, 20, 10, 30, 30, 15, 40, 20, 10, 30]
    for col, width in enumerate(column_widths, 1):
        ws.column_dimensions[get_column_letter(col)].width = width

    ws.row_dimensions[1].height = 25

    ws.freeze_panes = "A2"

    ws.auto_filter.ref = f"A1:P{len(candidates) + 1}"

    wb.save(filepath)
    return filepath
