# 巧乐兹 Agent —— 桌面 AI 高考志愿顾问

> **基于大模型的桌面级智能高考志愿辅助填报系统**
> 
> 本项目结合了大语言模型的逻辑推理能力、实时网络信息检索增强（RAG）以及专业的本地报考知识库，为用户提供客观、科学的高考志愿填报建议。系统采用轻量级 WebView 渲染架构，为用户提供跨平台的原生桌面交互体验。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)

---

## 模块化系统架构
本项目采用前（HTML/CSS/JS）后（Python）端解耦的模块化设计，具备良好的代码组织结构与扩展性，支持直接通过 PyWebView 渲染原生桌面视窗。

```text
qiaolezi-agent/
├── core/                       # 核心业务引擎
│   ├── config.py               # 环境及 API 密钥动态管理
│   ├── slots.py                # 实体抽取与志愿档案槽位管理
│   ├── search.py               # 联网信息增强检索模块
│   ├── gaokao_data.py          # 录取数据查询引擎
│   └── advisor.py              # 大模型对话代理与状态机
├── frontend/                   # 桌面交互界面层
│   ├── index.html              # 主界面结构
│   ├── css/                    # 模块化样式 (base, layout, components, chat)
│   └── js/                     # 模块化逻辑 (api桥接, window控制, chat业务)
├── knowledge_base.md           # 高考志愿方法论与本地知识库
├── system_prompt.md            # 系统基座提示词 (Persona)
├── main.py                     # 应用主入口
└── .env                        # 环境变量与配置文件 (首次配置后自动生成)
```

## 核心特色

1. **全新现代 GUI 交互界面**：基于 Webview 构建，抛弃传统黑底白字，采用不可拉伸的固定视窗，保证内容排版稳定，全交互加入平滑过渡动画，视觉体验更自然。
2. **可视化槽位面板**：系统会在聊天过程中自动从您的自然语言中抽取「省份」、「分数/位次」、「选科」、「地域」、「家庭资源」、「诉求」6 大核心槽位，并实时显示在侧边栏。
3. **张雪峰式人设**：完全告别“人工智能客服”的机械感和幼稚感。AI 顾问化身张雪峰老师，一针见血、尖酸刻薄、用血淋淋的现实敲醒各种不切实际的幻想。
4. **图形化配置引导**：纯小白友好。一键填写并选择服务商（如 DeepSeek 等），配置自动持久化。
5. **联网查询与本地知识双驱动**：在给出判断时，自动检索搜狗及全网最新高考数据或录取政策，杜绝 AI 胡编乱造分数线。

## 快速开始

### 1. 准备您的 Python 环境
推荐使用 Conda 创建专用的 Python 3.10+ 环境：
```bash
conda create -n qiaolezi python=3.10
conda activate qiaolezi
```

### 2. 安装基础依赖
使用项目自带的 `requirements.txt` 一键安装所需依赖：
```bash
pip install -r requirements.txt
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
