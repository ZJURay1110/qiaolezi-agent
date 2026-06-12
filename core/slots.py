import re

class SlotManager:
    def __init__(self):
        self.reset()

    def reset(self):
        self.slots = {
            "province":     {"label": "省份", "filled": False, "value": ""},
            "score_rank":   {"label": "分数/位次", "filled": False, "value": ""},
            "subject":      {"label": "选科", "filled": False, "value": ""},
            "interest":     {"label": "专业兴趣/厌恶", "filled": False, "value": ""},
            "region":       {"label": "地域偏好", "filled": False, "value": ""},
            "family":       {"label": "家庭资源", "filled": False, "value": ""},
            "goal":         {"label": "核心诉求", "filled": False, "value": ""},
        }

    def filled_slots(self):
        return {k: v for k, v in self.slots.items() if v["filled"]}

    def missing_slots(self):
        return [k for k, v in self.slots.items() if not v["filled"]]

    def slots_summary(self):
        lines = []
        for k, v in self.slots.items():
            status = "[OK]" if v["filled"] else "[ ]"
            lines.append(f"  {status} {v['label']}: {v['value'] if v['filled'] else '(未填)'}")
        return "\n".join(lines)

    def extract_slots_from_message(self, msg):
        updated = []
        msg_lower = msg.lower()

        provinces = [
            "北京", "天津", "上海", "重庆", "河北", "山西", "辽宁", "吉林",
            "黑龙江", "江苏", "浙江", "安徽", "福建", "江西", "山东", "河南",
            "湖北", "湖南", "广东", "海南", "四川", "贵州", "云南", "陕西",
            "甘肃", "青海", "台湾", "内蒙古", "广西", "西藏", "宁夏", "新疆",
        ]
        for p in provinces:
            if p in msg and not self.slots["province"]["filled"]:
                self.slots["province"]["value"] = p
                self.slots["province"]["filled"] = True
                updated.append(f"省份→{p}")

        score_match = re.search(r'(\d{3})\s*分|考了\s*(\d{3})', msg)
        score_val = score_match.group(1) or score_match.group(2) if score_match else None
        
        rank_match = re.search(r'(?:位次|排名)(?:大概是?|大约|大概|是)?\s*(\d{1,3}万\d?|\d{3,7})|(\d{1,3}万\d?|\d{3,7})\s*[位名]', msg)
        rank_val = rank_match.group(1) or rank_match.group(2) if rank_match else None

        if score_val and not self.slots["score_rank"]["filled"]:
            self.slots["score_rank"]["value"] = score_val + "分"
            self.slots["score_rank"]["filled"] = True
            updated.append(f"分数→{score_val}分")
            
        if rank_val and not self.slots["score_rank"]["filled"]:
            self.slots["score_rank"]["value"] = "位次" + rank_val
            self.slots["score_rank"]["filled"] = True
            updated.append(f"位次→{rank_val}")
        elif rank_val and self.slots["score_rank"]["filled"] and "位次" not in self.slots["score_rank"]["value"]:
            self.slots["score_rank"]["value"] += " / 位次" + rank_val
            updated.append(f"位次→{rank_val}")

        for subj in ["物理", "历史", "物化生", "物化地", "物化政", "物生政",
                      "史政地", "史政生", "史地生", "理科", "文科"]:
            if subj in msg and not self.slots["subject"]["filled"]:
                self.slots["subject"]["value"] = subj
                self.slots["subject"]["filled"] = True
                updated.append(f"选科→{subj}")
                break

        for r in ["省内", "本省", "离家近", "北上广", "江浙沪", "北京", "上海",
                   "深圳", "广州", "杭州", "成都", "武汉", "南京", "西安"]:
            if r in msg and not self.slots["region"]["filled"]:
                self.slots["region"]["value"] = r
                self.slots["region"]["filled"] = True
                updated.append(f"地域→{r}")
                break

        for fw in ["电力", "电网", "铁路", "医生", "教师", "老师", "做生意",
                    "公务员", "烟草", "石油", "普通家庭", "没资源", "工薪", "没什么资源", "没啥资源"]:
            if fw in msg and not self.slots["family"]["filled"]:
                self.slots["family"]["value"] = fw
                self.slots["family"]["filled"] = True
                updated.append(f"家庭→{fw}")
                break

        for interest in ["计算机", "电气", "电子", "医学", "师范", "法学", "金融", "财经", "管理", "外语", "机械", "土木", "生化环材", "农林", "艺术", "体育"]:
            if interest in msg and not self.slots["interest"]["filled"]:
                self.slots["interest"]["value"] = interest
                self.slots["interest"]["filled"] = True
                updated.append(f"兴趣→{interest}")
                break

        for g in ["就业", "考公", "考研", "稳定", "高薪", "赚钱", "深造", "出国"]:
            if g in msg and not self.slots["goal"]["filled"]:
                self.slots["goal"]["value"] = g
                self.slots["goal"]["filled"] = True
                updated.append(f"诉求→{g}")
                break

        return updated

def is_consultation_intent(msg):
    keywords = [
        "高考", "志愿", "选专业", "报学校", "报志愿", "填志愿", "选科",
        "分科", "考研", "选学校", "大学", "专业", "就业", "考公",
        "能报", "能上", "推荐", "建议", "帮忙看", "帮我选",
    ]
    return any(kw in msg for kw in keywords)
