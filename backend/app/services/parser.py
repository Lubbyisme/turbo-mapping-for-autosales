import pdfplumber
import docx
from typing import Dict, List, Optional
import re
from datetime import datetime


class ResumeParser:
    def __init__(self):
        self.confidence_threshold = 0.7

    async def parse_file(self, filepath: str, file_type: str) -> Dict:
        if file_type == "pdf":
            return await self.parse_pdf(filepath)
        elif file_type in ["docx", "doc"]:
            return await self.parse_docx(filepath)
        elif file_type == "txt":
            return await self.parse_txt(filepath)
        else:
            raise ValueError(f"不支持的文件格式: {file_type}")

    async def parse_pdf(self, filepath: str) -> Dict:
        text = ""
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

        return self.parse_text(text)

    async def parse_docx(self, filepath: str) -> Dict:
        doc = docx.Document(filepath)
        text = "\n".join([para.text for para in doc.paragraphs])

        tables = []
        for table in doc.tables:
            table_text = []
            for row in table.rows:
                row_text = [cell.text for cell in row.cells]
                table_text.append(" | ".join(row_text))
            tables.append("\n".join(table_text))

        full_text = text + "\n" + "\n".join(tables)
        return self.parse_text(full_text)

    async def parse_txt(self, filepath: str) -> Dict:
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read()
        return self.parse_text(text)

    def parse_text(self, text: str) -> Dict:
        result = {
            "name": self.extract_name(text),
            "phone": self.extract_phone(text),
            "email": self.extract_email(text),
            "title": self.extract_title(text),
            "company": self.extract_company(text),
            "region": self.extract_region(text),
            "experience_years": self.extract_experience_years(text),
            "education_summary": self.extract_education(text),
            "experiences": self.extract_experiences(text),
            "education": self.extract_education_list(text),
            "skills": self.extract_skills(text),
            "projects": [],
            "confidence": self.calculate_confidence(text)
        }

        return result

    def extract_name(self, text: str) -> Optional[str]:
        patterns = [
            r"姓名[：:]\s*([\u4e00-\u9fa5]{2,4})",
            r"^([\u4e00-\u9fa5]{2,4})\s{2,}",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        lines = text.split("\n")
        for line in lines[:5]:
            line = line.strip()
            if 2 <= len(line) <= 4 and re.match(r"^[\u4e00-\u9fa5]+$", line):
                return line
        return None

    def extract_phone(self, text: str) -> Optional[str]:
        patterns = [
            r"(\d{11})",
            r"电话[：:]\s*(\d{11})",
            r"手机[：:]\s*(\d{11})",
            r"联系[：:]\s*(\d{11})",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return None

    def extract_email(self, text: str) -> Optional[str]:
        pattern = r"([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})"
        match = re.search(pattern, text)
        return match.group(1) if match else None

    def extract_title(self, text: str) -> Optional[str]:
        patterns = [
            r"(区域销售经理|销售总监|区域经理|渠道经理|大客户经理|城市经理|省区总监|大区总监|全国销售负责人|市场经理|市场总监|产品经理|品牌经理|数字营销经理)",
            r"职位[：:]\s*([\u4e00-\u9fa5a-zA-Z\s]{4,20})",
            r"岗位[：:]\s*([\u4e00-\u9fa5a-zA-Z\s]{4,20})",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1) if match.lastindex is None else match.group(match.lastindex)
        return None

    def extract_company(self, text: str) -> Optional[str]:
        patterns = [
            r"(比亚迪|吉利|长城|长安|奇瑞|上汽|广汽|一汽|东风|蔚来|小鹏|理想|大众|丰田|本田|通用|奔驰|宝马|奥迪|特斯拉)",
            r"公司[：:]\s*([\u4e00-\u9fa5a-zA-Z\s]{4,30})",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1) if match.lastindex is None else match.group(match.lastindex)
        return None

    def extract_region(self, text: str) -> Optional[str]:
        regions = {
            "华东": ["上海", "江苏", "浙江", "安徽", "山东"],
            "华南": ["广东", "广西", "福建", "海南"],
            "华北": ["北京", "天津", "河北", "山西", "内蒙古"],
            "华中": ["湖北", "湖南", "河南", "江西"],
            "西南": ["四川", "重庆", "云南", "贵州", "西藏"],
            "西北": ["陕西", "甘肃", "青海", "宁夏", "新疆"],
            "东北": ["辽宁", "吉林", "黑龙江"]
        }

        for region, provinces in regions.items():
            for province in provinces:
                if province in text:
                    return region

        major_cities = ["北京", "上海", "广州", "深圳", "杭州", "南京", "成都", "武汉", "西安"]
        for city in major_cities:
            if city in text:
                return city

        return None

    def extract_experience_years(self, text: str) -> Optional[int]:
        patterns = [
            r"(\d+)\s*年(?:以上)?\s*(?:工作|经验)",
            r"工作(?:经验|年限)[：:]\s*(\d+)",
            r"(\d+)\s*年(?:工龄|经验)",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return int(match.group(1))
        return None

    def extract_education(self, text: str) -> Optional[str]:
        patterns = [
            r"([\u4e00-\u9fa5]+\s*(?:大学|学院|学校))\s*[-|]\s*([\u4e00-\u9fa5]+(?:专业)?)",
            r"学历[：:]\s*([\u4e00-\u9fa5]+)",
            r"(本科|硕士|博士|大专|高中|中专)",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        return None

    def extract_experiences(self, text: str) -> List[Dict]:
        experiences = []
        exp_blocks = re.split(r"\n(?=工作经历|职业经历|工作经历描述|任职经历)", text)

        for block in exp_blocks[:5]:
            if len(block) > 20:
                exp = {
                    "company": self.extract_company(block),
                    "title": self.extract_title(block),
                    "description": block[:200]
                }
                if exp["company"] or exp["title"]:
                    experiences.append(exp)

        return experiences

    def extract_education_list(self, text: str) -> List[Dict]:
        education_list = []
        edu_blocks = re.split(r"\n(?=教育背景|学历背景)", text)

        for block in edu_blocks[:3]:
            if len(block) > 10:
                edu = {
                    "school": self.extract_school(block),
                    "degree": self.extract_degree(block),
                    "major": self.extract_major(block),
                    "description": block[:100]
                }
                if edu["school"]:
                    education_list.append(edu)

        return education_list

    def extract_school(self, text: str) -> Optional[str]:
        patterns = [
            r"([\u4e00-\u9fa5]+\s*(?:大学|学院|学校))",
            r"毕业于\s*([\u4e00-\u9fa5]+\s*(?:大学|学院|学校))",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return None

    def extract_degree(self, text: str) -> Optional[str]:
        patterns = [(r"(博士|硕士|本科|大专|高中|中专)", 1)]
        for pattern, group in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(group)
        return None

    def extract_major(self, text: str) -> Optional[str]:
        pattern = r"([\u4e00-\u9fa5]+(?:专业|学))"
        match = re.search(pattern, text)
        return match.group(1) if match else None

    def extract_skills(self, text: str) -> List[str]:
        skill_keywords = [
            "汽车销售", "团队管理", "经销商管理", "渠道管理", "大客户销售",
            "新能源", "自动驾驶", "智能座舱", "市场营销", "品牌管理",
            "数字营销", "SEM", "SEO", "CRM", "ERP", "项目管理",
            "团队建设", "绩效管理", "预算管理", "商务谈判"
        ]

        found_skills = []
        for skill in skill_keywords:
            if skill in text:
                found_skills.append(skill)

        return found_skills[:20]

    def calculate_confidence(self, text: str) -> float:
        fields_found = 0
        total_fields = 6

        if self.extract_name(text):
            fields_found += 1
        if self.extract_phone(text):
            fields_found += 1
        if self.extract_email(text):
            fields_found += 1
        if self.extract_title(text):
            fields_found += 1
        if self.extract_company(text):
            fields_found += 1
        if self.extract_experience_years(text):
            fields_found += 1

        return fields_found / total_fields
