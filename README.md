# 巧乐兹 Agent —— 桌面级 AI 高考志愿顾问

> **全新模块化升级**：告别繁琐的命令行交互，全新的桌面级原生应用架构！完美融合“浙大蓝”色彩美学与 macOS 毛玻璃质感设计。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)

---

## 模块化系统架构
本项目已经过全面重构，采用了前（HTML/CSS/JS）后（Python）端解耦分离的模块化设计，支持直接通过 PyWebView 渲染原生桌面窗口，且完美支持一键打包为 `.exe`。

```text
qiaolezi-agent/
├── core/                       # 核心业务引擎
│   ├── config.py               # 环境及 API Key 动态管理
│   ├── slots.py                # 志愿档案槽位管理与意图提取
│   ├── search.py               # 联网信息增强检索模块
│   ├── gaokao_data.py          # 真实录取数据查询引擎
│   └── advisor.py              # 大模型对话代理与状态机
├── frontend/                   # 桌面原生界面 
│   ├── index.html              # 主界面结构 (无边框窗口布局)
│   ├── css/style.css           # “浙大蓝”美学与毛玻璃设计规范
│   └── js/script.js            # JS-Python 双向通信与渲染逻辑
├── knowledge_base.md           # 高考志愿方法论与本地知识库
├── system_prompt.md            # 系统基座提示词 (Persona)
├── main.py                     # 应用主入口
└── .env                        # 本地化配置文件
```

## 核心特色

1. **全新现代 GUI 交互界面**：基于 Webview 构建，采用类苹果设计的侧边栏与透明底轨，抛弃传统黑底白字的命令行模式。
2. **可视化槽位面板**：系统会在聊天过程中自动从您的自然语言中抽取「省份」、「分数/位次」、「选科」、「地域」、「家庭资源」、「诉求」6 大核心槽位，并实时显示在侧边栏。
3. **图形化配置引导**：纯小白友好。首次进入客户端，界面会强制弹出图形化设置中心，一键填写并选择服务商（如 DeepSeek、通义千问等），配置自动持久化。
4. **联网查询与本地知识双驱动**：在给出判断时，它会在后台自动检索百度最新高考数据或录取政策，从而杜绝 AI 胡编乱造分数线。

## 快速开始

### 1. 准备您的 Python 环境
推荐使用我们在 `env.md` 中指定的专用 Conda 环境：
```bash
conda activate xuefeng
```

### 2. 安装基础依赖
```bash
pip install pywebview openai
```

### 3. 一键启动
```bash
python main.py
```
*(系统会自动打开无边框客户端视窗，请在界面设置中填写您的 API Key 即可畅快使用！)*

## 未来扩展：打包为独立的 .exe
得益于现在的模块化解耦架构，后续想要打包分发给完全不懂代码的家长使用时，只需执行：
```bash
pip install pyinstaller
pyinstaller -w -F --add-data "frontend;frontend" --add-data "knowledge_base.md;." --add-data "system_prompt.md;." main.py
```

## 开源协议与免责声明
MIT License。

> **免责声明**：本系统所给出的所有冲稳保建议及录取数据均来自于公开网络的即时检索与 AI 推理，仅作志愿填报的**辅助参考**。高考志愿事关重大，最终填报请务必以各省教育考试院下发的**官方招生计划和指南为准**！
