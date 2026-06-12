import os
import sys

try:
    import webview
except ImportError:
    print("Pywebview 未安装。请运行: pip install pywebview")
    sys.exit(1)

from core.advisor import GaokaoAdvisor
from core.config import update_api_key

class Api:
    def __init__(self):
        self.advisor = GaokaoAdvisor()

    def has_api_key(self):
        key = self.advisor.config.get("api_key")
        return bool(key and key.strip() and key != "sk-none")

    def get_config(self):
        return {
            "api_key": self.advisor.config.get("api_key", ""),
            "provider": os.environ.get("LLM_PROVIDER", "deepseek")
        }

    def save_settings(self, provider, api_key):
        update_api_key(api_key, provider)
        self.advisor.update_client()
        
        # Save to .env so it persists
        env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
        lines = []
        if os.path.exists(env_path):
            with open(env_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
        
        if lines and not lines[-1].endswith('\n'):
            lines[-1] += '\n'
        
        # update or add
        with open(env_path, "w", encoding="utf-8") as f:
            prov_found = False
            key_found = False
            for line in lines:
                if line.startswith("LLM_PROVIDER="):
                    f.write(f"LLM_PROVIDER={provider}\n")
                    prov_found = True
                elif line.startswith("LLM_API_KEY="):
                    f.write(f"LLM_API_KEY={api_key}\n")
                    key_found = True
                else:
                    f.write(line)
            if not prov_found:
                f.write(f"LLM_PROVIDER={provider}\n")
            if not key_found:
                f.write(f"LLM_API_KEY={api_key}\n")
                
        return True

    def send_message(self, text):
        return self.advisor.chat(text)

    def get_slots(self):
        return self.advisor.slot_manager.slots

    def reset_chat(self):
        self.advisor.reset()
        return True

    def minimize_window(self):
        if webview.windows:
            webview.windows[0].minimize()

    def toggle_maximize(self):
        if webview.windows:
            webview.windows[0].toggle_fullscreen()

    def close_window(self):
        if webview.windows:
            webview.windows[0].destroy()

    def resize_window(self, width, height):
        if webview.windows:
            webview.windows[0].resize(width, height)
            
    def move_window(self, x, y):
        if webview.windows:
            webview.windows[0].move(x, y)

if __name__ == '__main__':
    api = Api()
    frontend_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'frontend', 'index.html')
    
    webview.create_window(
        '巧乐兹志愿顾问', 
        url=frontend_path, 
        js_api=api,
        width=1000, 
        height=700,
        min_size=(800, 600),
        frameless=True,
        easy_drag=False
    )


    # 使用 private_mode=True 强制清除 WebView 缓存，确保 HTML/JS/CSS 更新立刻生效
    webview.start(private_mode=True)
