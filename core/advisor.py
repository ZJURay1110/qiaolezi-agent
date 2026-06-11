import os
import re
from openai import OpenAI
from core.config import resolve_config, load_dotenv
from core.slots import SlotManager, is_consultation_intent
from core.search import web_search, should_search

try:
    from core.gaokao_data import query_admission, format_admission_info
    HAS_DATA_MODULE = True
except ImportError:
    HAS_DATA_MODULE = False

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KNOWLEDGE_BASE_PATH = os.path.join(HERE, "knowledge_base.md")
SYSTEM_PROMPT_PATH = os.path.join(HERE, "system_prompt.md")

# Ensure .env is loaded on startup if it exists
load_dotenv(os.path.join(HERE, ".env"))

def load_file(path):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return ""

def cleanup_format(text):
    if not text:
        return text
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'^#{1,6}\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\s*[-*]\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\s*\d+[\.\、]\s*', '', text, flags=re.MULTILINE)
    return text.strip()

class GaokaoAdvisor:
    def __init__(self):
        self.config = resolve_config()
        self.client = None
        if self.config.get("api_key"):
            self.client = OpenAI(base_url=self.config["base_url"], api_key=self.config["api_key"])
        self.knowledge_base = load_file(KNOWLEDGE_BASE_PATH)
        self.system_prompt = load_file(SYSTEM_PROMPT_PATH)
        self.conversation = []
        self.slot_manager = SlotManager()

    def update_client(self):
        self.config = resolve_config()
        if self.config.get("api_key"):
            self.client = OpenAI(base_url=self.config["base_url"], api_key=self.config["api_key"])
        else:
            self.client = None

    def _build_system_message(self):
        kb_summary = self.knowledge_base
        slots_status = self.slot_manager.slots_summary()
        search_note = ""
        if self.config.get("enable_search"):
            search_note = "\n\n【联网搜索已启用。遇到最新政策/分数线/就业数据等问题时，请在回答中说明需要搜索最新信息，或使用搜索工具查询。】"

        full_system = f"""{self.system_prompt}

{search_note}

【知识库参考】
{kb_summary}

【当前用户信息采集状态】
{slots_status}

请在回答时：
1. 如果用户信息不全，追问缺失的槽位（用自然的方式，不要像填表）。
2. 如果信息已经足够（至少省份+分数/位次+核心诉求），给出冲稳保推荐。
3. 遇到需要最新数据时，提示用户"建议查XX官方渠道"，或主动搜索。
4. 保持直爽、接地气的风格。"""
        return full_system

    def chat(self, user_msg):
        if not self.client:
            return "请先配置 API Key。"

        if is_consultation_intent(user_msg):
            updates = self.slot_manager.extract_slots_from_message(user_msg)
        else:
            updates = []

        system_msg = self._build_system_message()
        messages = [{"role": "system", "content": system_msg}]
        
        for h in self.conversation[-20:]:
            messages.append(h)
        messages.append({"role": "user", "content": user_msg})

        if updates:
            hint = f"(系统自动识别到: {', '.join(updates)}。请在回复中确认并追问缺失信息。)"
            messages.append({"role": "system", "content": hint})

        search_results = None
        if self.config.get("enable_search") and should_search(user_msg):
            school_match = re.findall(r'[一-鿿]{2,6}(?:大学|学院)', user_msg)
            prov_match = re.findall(r'(北京|天津|上海|重庆|河北|山西|辽宁|吉林|黑龙江|江苏|浙江|安徽|福建|江西|山东|河南|湖北|湖南|广东|广西|海南|四川|贵州|云南|陕西|甘肃|青海|台湾|内蒙古|西藏|宁夏|新疆)', user_msg)

            if school_match and prov_match and HAS_DATA_MODULE:
                try:
                    raw = query_admission(school_match[0], prov_match[0])
                    admission_text = format_admission_info(raw)
                    if admission_text and "暂无" not in admission_text:
                        search_hint = f"【真实录取数据搜索】\n{admission_text}"
                        messages.append({"role": "system", "content": search_hint})
                        search_results = "data_module_used"
                except:
                    pass

            if not search_results:
                search_query = user_msg[:100]
                search_results = web_search(search_query)
                if search_results:
                    search_hint = f"【搜索结果】\n" + "\n".join(
                        f"· {r}" for r in search_results[:3]
                    )
                    messages.append({"role": "system", "content": search_hint})

        try:
            kwargs = dict(
                model=self.config["model"],
                messages=messages,
                temperature=self.config.get("temperature", 0.7),
            )
            if self.config.get("max_tokens") is not None:
                kwargs["max_tokens"] = self.config["max_tokens"]
            resp = self.client.chat.completions.create(**kwargs)
            reply = resp.choices[0].message.content
        except Exception as e:
            reply = f"出错了：{e}\n请检查 API 配置（base_url, api_key, model 是否正确）。"

        reply = cleanup_format(reply)

        self.conversation.append({"role": "user", "content": user_msg})
        self.conversation.append({"role": "assistant", "content": reply})

        return reply

    def reset(self):
        self.conversation = []
        self.slot_manager.reset()
