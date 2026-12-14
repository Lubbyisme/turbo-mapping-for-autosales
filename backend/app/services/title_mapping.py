from typing import Dict, List, Optional, Set


class TitleMappingLibrary:
    def __init__(self):
        self.function_categories = {
            "front": {"name": "前台", "titles": []},
            "middle": {"name": "中台", "titles": []},
            "back": {"name": "后台", "titles": []},
            "executive": {"name": "高管", "titles": []}
        }

        self.title_mappings = self.build_title_mappings()
        self.career_paths = self.build_career_paths()
        self.custom_mappings = {}
        self.learning_history = []

        self.regions = {
            "华东": ["上海", "江苏", "浙江", "安徽", "山东"],
            "华南": ["广东", "广西", "福建", "海南"],
            "华北": ["北京", "天津", "河北", "山西", "内蒙古"],
            "华中": ["湖北", "湖南", "河南", "江西"],
            "西南": ["四川", "重庆", "云南", "贵州", "西藏"],
            "西北": ["陕西", "甘肃", "青海", "宁夏", "新疆"],
            "东北": ["辽宁", "吉林", "黑龙江"]
        }

        self.brand_categories = {
            "自主品牌": ["比亚迪", "吉利", "长城", "长安", "奇瑞", "上汽乘用车", "广汽乘用车", "一汽红旗", "东风风神", "北汽"],
            "新势力": ["蔚来", "小鹏", "理想", "哪吒", "零跑", "威马", "高合", "极氪", "问界", "阿维塔"],
            "合资品牌": ["一汽大众", "上汽大众", "一汽丰田", "广汽丰田", "东风本田", "广汽本田", "东风日产", "上汽通用", "长安福特", "北京现代"],
            "外资豪华": ["奔驰", "宝马", "奥迪", "保时捷", "捷豹路虎", "凯迪拉克", "雷克萨斯", "沃尔沃"],
            "商用车": ["解放", "重汽", "陕汽", "宇通", "金龙", "比亚迪商用车", "北汽福田"]
        }

    def build_title_mappings(self) -> Dict:
        mappings = {
            "区域销售经理": {
                "function": "front",
                "category": "sales",
                "english": ["Regional Sales Manager", "Area Sales Manager", "RSM", "ASM"],
                "synonyms": ["区域经理", "区域销售负责人", "区域业务经理", "Area Manager"],
                "path_to_same": ["渠道经理", "大客户销售经理", "城市经理", "省区车业务负责人"],
                "path_to_middle": ["区域市场经理", "产品营销经理"],
                "path_to_executive": ["销售总监", "大区总监", "省区总监"]
            },
            "销售总监": {
                "function": "back",
                "category": "sales",
                "english": ["Sales Director", "Sales Head"],
                "synonyms": ["销售负责人", "业务总监", "全国销售总监", "销售VP"],
                "path_to_same": ["大区总监", "全国销售负责人", "区域总监"],
                "path_to_middle": [],
                "path_to_executive": ["销售副总裁", "副总裁"]
            },
            "区域经理": {
                "function": "front",
                "category": "sales",
                "english": ["Regional Manager", "District Manager", "RM", "DM"],
                "synonyms": ["大区经理", "省区经理", "区域负责人"],
                "path_to_same": ["区域销售经理", "渠道经理", "城市经理"],
                "path_to_middle": ["区域市场经理"],
                "path_to_executive": ["大区总监", "省区总监"]
            },
            "渠道经理": {
                "function": "front",
                "category": "sales",
                "english": ["Channel Manager", "Distribution Manager"],
                "synonyms": ["经销商经理", "分销经理", "渠道负责人", "经销网络经理"],
                "path_to_same": ["区域销售经理", "大客户销售经理", "城市经理"],
                "path_to_middle": ["市场经理", "品牌经理"],
                "path_to_executive": ["销售总监", "大区总监"]
            },
            "大客户销售经理": {
                "function": "front",
                "category": "sales",
                "english": ["Key Account Manager", "KAM", "Major Account Manager"],
                "synonyms": ["KA经理", "重点客户经理", "大客户经理", "战略客户经理"],
                "path_to_same": ["区域销售经理", "渠道经理", "城市经理"],
                "path_to_middle": ["战略客户总监", "大客户总监"],
                "path_to_executive": ["销售总监", "全国销售负责人"]
            },
            "城市经理": {
                "function": "front",
                "category": "sales",
                "english": ["City Manager", "City Sales Manager", "CM"],
                "synonyms": ["城市销售经理", "市级经理", "城市业务负责人"],
                "path_to_same": ["区域销售经理", "渠道经理"],
                "path_to_middle": [],
                "path_to_executive": ["省区经理", "省区总监"]
            },
            "省区车业务负责人": {
                "function": "front",
                "category": "sales",
                "english": ["Provincial Vehicle Business Head", "Provincial Manager"],
                "synonyms": ["省区业务负责人", "省区车业务经理", "省级负责人"],
                "path_to_same": ["区域销售经理", "省区总监", "大区总监"],
                "path_to_middle": [],
                "path_to_executive": ["大区总监", "全国销售负责人"]
            },
            "省区总监": {
                "function": "back",
                "category": "sales",
                "english": ["Provincial Director", "Provincial Sales Director"],
                "synonyms": ["省级总监", "省区负责人", "省区总经理"],
                "path_to_same": ["大区总监", "区域总监", "全国销售负责人"],
                "path_to_middle": [],
                "path_to_executive": ["全国销售负责人", "销售总监", "销售副总裁"]
            },
            "大区总监": {
                "function": "back",
                "category": "sales",
                "english": ["Regional Director", "Regional Sales Director", "RD", "RSD"],
                "synonyms": ["区域总监", "大区销售总监", "区域负责人"],
                "path_to_same": ["全国销售负责人", "销售总监", "省区总监"],
                "path_to_middle": [],
                "path_to_executive": ["销售副总裁", "副总裁", "全国销售负责人"]
            },
            "全国销售负责人": {
                "function": "back",
                "category": "sales",
                "english": ["National Sales Head", "National Sales Director", "NSH"],
                "synonyms": ["全国销售总监", "全国业务负责人", "销售一号位", "全国销售总经理"],
                "path_to_same": ["大区总监", "销售总监", "分公司负责人"],
                "path_to_middle": [],
                "path_to_executive": ["销售副总裁", "副总裁", "VP of Sales"]
            },
            "分公司负责人": {
                "function": "back",
                "category": "sales",
                "english": ["Branch Manager", "Branch Director", "GM"],
                "synonyms": ["分公司总经理", "分支机构负责人", "区域总经理"],
                "path_to_same": ["大区总监", "全国销售负责人"],
                "path_to_middle": [],
                "path_to_executive": ["副总裁", "销售副总裁"]
            },
            "销售运营负责人": {
                "function": "middle",
                "category": "sales_ops",
                "english": ["Sales Operations Head", "Sales Ops Director"],
                "synonyms": ["销售运营总监", "运营负责人", "销售运营经理"],
                "path_to_same": ["区域市场经理", "产品营销经理"],
                "path_to_middle": ["市场总监", "策略总监"],
                "path_to_executive": ["销售副总裁", "VP of Sales"]
            },
            "直售负责人": {
                "function": "front",
                "category": "direct_sales",
                "english": ["Direct Sales Head", "Direct Sales Director"],
                "synonyms": ["直营负责人", "直售总监", "直营销售负责人"],
                "path_to_same": ["区域销售经理", "全国销售负责人"],
                "path_to_middle": [],
                "path_to_executive": ["销售副总裁", "副总裁"]
            },
            "副总裁": {
                "function": "executive",
                "category": "executive",
                "english": ["Vice President", "VP", "Deputy President"],
                "synonyms": ["副总", "副总裁", "EVP", "SVP"],
                "path_to_same": ["总裁", "CEO"],
                "path_to_middle": [],
                "path_to_executive": ["总裁", "CEO", "董事长"]
            },
            "销售副总裁": {
                "function": "executive",
                "category": "executive",
                "english": ["VP of Sales", "Sales VP", "Vice President of Sales"],
                "synonyms": ["销售VP", "销售副总", "Sales Vice President"],
                "path_to_same": ["副总裁", "全国销售负责人"],
                "path_to_middle": [],
                "path_to_executive": ["总裁", "CEO"]
            },
            "市场经理": {
                "function": "middle",
                "category": "marketing",
                "english": ["Marketing Manager", "Brand Manager"],
                "synonyms": ["品牌经理", "市场部经理", "营销经理"],
                "path_to_same": ["数字营销经理", "产品营销经理", "区域市场经理"],
                "path_to_middle": ["市场总监", "品牌总监"],
                "path_to_executive": ["市场副总裁", "CMO"]
            },
            "区域市场经理": {
                "function": "middle",
                "category": "marketing",
                "english": ["Regional Marketing Manager", "Area Marketing Manager"],
                "synonyms": ["区域营销经理", "地区市场经理"],
                "path_to_same": ["市场经理", "产品营销经理"],
                "path_to_middle": ["市场总监", "品牌总监"],
                "path_to_executive": ["市场副总裁"]
            },
            "产品营销经理": {
                "function": "middle",
                "category": "marketing",
                "english": ["Product Marketing Manager", "PMM"],
                "synonyms": ["产品市场经理", "产品推广经理"],
                "path_to_same": ["市场经理", "品牌经理"],
                "path_to_middle": ["产品市场总监", "市场总监"],
                "path_to_executive": ["市场副总裁"]
            },
            "数字营销经理": {
                "function": "middle",
                "category": "digital_marketing",
                "english": ["Digital Marketing Manager", "Online Marketing Manager"],
                "synonyms": ["线上营销经理", "数字营销总监", "电商营销经理"],
                "path_to_same": ["市场经理", "电商运营经理"],
                "path_to_middle": ["数字营销总监", "电商总监"],
                "path_to_executive": ["电商副总裁", "CDO"]
            },
            "市场总监": {
                "function": "back",
                "category": "marketing",
                "english": ["Marketing Director", "Marketing Head"],
                "synonyms": ["市场负责人", "市场营销总监", "品牌总监"],
                "path_to_same": ["大区总监", "全国市场负责人"],
                "path_to_middle": [],
                "path_to_executive": ["市场副总裁", "CMO", "副总裁"]
            }
        }

        for title, mapping in mappings.items():
            func = mapping.get("function", "front")
            if func in self.function_categories:
                self.function_categories[func]["titles"].append(title)

        return mappings

    def build_career_paths(self) -> Dict:
        return {
            "front_to_middle": {
                "from": ["区域销售经理", "渠道经理", "大客户销售经理", "城市经理"],
                "to": ["市场经理", "区域市场经理", "产品营销经理", "数字营销经理"],
                "description": "从前台销售转向中台市场"
            },
            "front_to_back": {
                "from": ["区域销售经理", "省区总监", "大区总监"],
                "to": ["销售总监", "全国销售负责人", "市场总监"],
                "description": "从前台销售晋升到后台管理"
            },
            "middle_to_executive": {
                "from": ["市场经理", "区域市场经理", "产品营销经理", "市场总监"],
                "to": ["副总裁", "销售副总裁", "市场副总裁"],
                "description": "从中台晋升到高管"
            },
            "front_to_executive": {
                "from": ["大区总监", "全国销售负责人", "销售总监"],
                "to": ["副总裁", "销售副总裁"],
                "description": "从前台直接晋升到高管"
            }
        }

    def get_title_mapping(self, title: str) -> Optional[Dict]:
        return self.title_mappings.get(title)

    def expand_keywords(self, title: str, levels: int = 1) -> Set[str]:
        keywords = {title}
        mapping = self.get_title_mapping(title)

        if not mapping:
            return keywords

        keywords.update(mapping.get("synonyms", []))
        keywords.update(mapping.get("english", []))

        if levels >= 1:
            keywords.update(mapping.get("path_to_same", []))

        if levels >= 2:
            keywords.update(mapping.get("path_to_middle", []))
            keywords.update(mapping.get("path_to_executive", []))

        return keywords

    def analyze_career_path(self, work_experiences: List[Dict], limit: int = 2) -> Optional[Dict]:
        if not work_experiences or len(work_experiences) == 0:
            return None

        recent_experiences = work_experiences[:limit]

        career_path = {
            "current": None,
            "previous": None,
            "trend": None,
            "from_function": None,
            "to_function": None,
            "expanded_titles": []
        }

        current_mapping = self.get_title_mapping(recent_experiences[0].get("title", ""))
        career_path["current"] = recent_experiences[0].get("title")
        career_path["from_function"] = current_mapping.get("function", "unknown") if current_mapping else "unknown"

        if len(recent_experiences) > 1:
            previous_mapping = self.get_title_mapping(recent_experiences[1].get("title", ""))
            career_path["previous"] = recent_experiences[1].get("title")
            career_path["to_function"] = previous_mapping.get("function", "unknown") if previous_mapping else "unknown"

            if career_path["from_function"] == "front" and career_path["to_function"] in ["middle", "back", "executive"]:
                career_path["trend"] = "front_to_middle_or_above"
            elif career_path["from_function"] == "middle" and career_path["to_function"] in ["back", "executive"]:
                career_path["trend"] = "middle_to_executive"
            elif career_path["from_function"] == career_path["to_function"]:
                career_path["trend"] = "lateral"

        career_path["expanded_titles"] = list(self.expand_keywords(recent_experiences[0].get("title", ""), limit))

        return career_path

    def match_region(self, candidate_region: str, target_region: str) -> bool:
        if not candidate_region or not target_region:
            return False

        if candidate_region == target_region:
            return True

        for province in self.regions.get(target_region, []):
            if province in candidate_region or candidate_region in province:
                return True

        return False

    def match_brand(self, candidate_company: str, target_brands: List[str]) -> Optional[str]:
        if not candidate_company or not target_brands:
            return None

        for brand in target_brands:
            if brand in candidate_company:
                return brand

        return None


title_mapping_library = TitleMappingLibrary()
