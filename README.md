# CampusIQ · 智能校园助手

基于 Streamlit + LangChain + ChromaDB 的校园服务问答系统，把大模型问答、RAG 检索、Agent 工具调用和教务数据整合在一个带角色权限的 Web 应用里。

## 功能

### 三种角色，页面按权限分发

| 角色 | 可见页面 |
| --- | --- |
| 学生 | 首页仪表盘、智能问答、我的课表、备考中心、个人中心 |
| 辅导员 | 首页仪表盘、学生概览、智能问答、个人中心 |
| 管理员 | 首页仪表盘、用户管理、知识库管理、系统看板、个人中心 |

### 核心能力

- **智能问答**：RAG 检索 + Agent 工具调用，支持流式输出
- **知识库管理**：上传 PDF / TXT / Markdown，自动切分入库，支持单文档删除与整库重建
- **Agent 工具**：天气查询、课表查询、考试提醒、规章检索（见 `agent_tools.py`）
- **会话管理**：多轮会话、历史切换、按用户隔离（见 `session_manager.py`）
- **教务数据**：课表、考试、注册信息以本地模块形式提供（见 `data/`）

## 技术栈

| 层 | 选型 |
| --- | --- |
| 界面 | Streamlit、Plotly、Pandas |
| 检索 | LangChain + ChromaDB，DashScope Embedding（`text-embedding-v1`） |
| 生成 | DashScope 兼容 OpenAI 协议（模型名见 `config.py`） |
| 切分 | 500 字符 / 50 重叠，召回 Top-4 |

## 目录结构

```
CampusIQ/
├── app.py               # Streamlit 主入口：登录、路由、页面渲染
├── config.py            # 模型、路径、切分与召回参数
├── rag_engine.py        # RAG 流程封装
├── kb_manager.py        # 知识库增删改、向量库重建
├── agent_tools.py       # Agent 工具：天气 / 课表 / 考试 / 规章
├── session_manager.py   # 会话与用户状态
├── data/
│   ├── documents/       # 示例知识库文档（虚构内容），启动时自动载入
│   ├── schedule_data.py # 课表数据
│   └── exam_data.py     # 考试数据
├── requirements.txt
└── start.bat            # Windows 一键启动
```

## 快速开始

1. 准备 Python 3.10+
2. 安装依赖：`pip install -r requirements.txt`
3. 复制 `.env.example` 为 `.env`，填入 DashScope API Key
4. 启动：`streamlit run app.py`，或 Windows 下双击 `start.bat`

首次启动会扫描 `data/documents/` 自动建立向量库，因此仓库没有携带 `chroma_db/`。

## 演示账号

| 角色 | 账号 | 密码 |
| --- | --- | --- |
| 学生 | `2024001` | `123` |
| 辅导员 | `T001` | `123` |
| 管理员 | `admin` | `admin123` |

## 说明

- 仓库不含 `.env`、虚拟环境和向量库；课表 / 考试 / 用户数据均为演示用。
- `data/documents/校园服务手册.txt` 是虚构的示例知识库文档，替换成自己的文档后在「知识库管理」页重建即可。
- 更换模型只需修改 `config.py` 中的 `LLM_MODEL` 与 `EMBEDDING_MODEL`。
- 天气工具使用公开的第三方天气接口，无需额外 Key。
