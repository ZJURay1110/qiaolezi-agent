import urllib.request
import urllib.parse
import re

SEARCH_ENGINE = "https://www.sogou.com/web?query="

def web_search(query, max_results=3):
    results = []
    try:
        url = SEARCH_ENGINE + urllib.parse.quote(query)
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
        with urllib.request.urlopen(req, timeout=10) as resp:
            html = resp.read().decode("utf-8", errors="ignore")

        snippets = re.findall(r'<div class="vrwrap.*?>(.*?)</div></div>', html, flags=re.DOTALL | re.IGNORECASE)
        if not snippets:
            body_match = re.search(r'<body[^>]*>(.*?)</body>', html, flags=re.DOTALL | re.IGNORECASE)
            if body_match:
                clean = re.sub(r'<script[^>]*>.*?</script>', ' ', body_match.group(1), flags=re.DOTALL)
                clean = re.sub(r'<style[^>]*>.*?</style>', ' ', clean, flags=re.DOTALL)
                clean = re.sub(r'<[^>]+>', ' ', clean)
                clean = re.sub(r'\s+', ' ', clean).strip()
                if len(clean) > 100:
                    results.append(clean[:500] + "...")
        else:
            for s in snippets[:max_results]:
                clean = re.sub(r'<[^>]+>', ' ', s)
                clean = re.sub(r'\s+', ' ', clean).strip()
                if len(clean) > 20:
                    results.append(clean[:200])

        return results if results else ["(搜索无结果，建议手动查询官方渠道)"]
    except Exception as e:
        return [f"(搜索暂时不可用: {e})"]

def should_search(msg):
    triggers = [
        "今年", "最新", "2026", "2025", "最近", "现在",
        "分数线", "录取分", "投档线", "招生计划", "录取",
        "政策", "变化", "改革", "新规",
        "就业率", "就业前景", "薪资", "月薪", "年薪",
        "排名", "第几名", "怎么样", "好不好",
        "能上", "能报", "能进", "稳不稳", "冲不冲",
        "多少分", "什么专业", "一本", "二本", "985", "211",
        "王牌专业", "优势", "缺点", "劣势", "值得", "推荐吗",
    ]
    return any(t in msg for t in triggers)
