## 🎯 一、目标架构概览

```mermaid
graph TD
    A[用户请求] --> B(API Gateway)
    B --> C{Router}
    C --> D[LangGraph Agent]
    D --> E[小模型服务]
    D --> F[外部大模型 API]
    D --> G[工具系统: DB/Search/Calculator]
    E --> H[(本地模型: 分类/NER/Embedding)]
    F --> I[Qwen / Spark / Azure OpenAI]
    G --> J[数据库/知识库/业务系统]
    D --> K[状态机: LangGraph]
    K --> L[返回结构化响应]
```

### ✅ 核心特点：
- 私有化部署：所有逻辑在企业内网运行
- 小模型本地运行（CPU/GPU）
- 大模型走外部 API（安全隔离 + 成本控制）
- 使用 **LangGraph** 实现可编排、带记忆的多步推理流程
- 支持 RAG、Function Calling、对话管理

---

## 🏗️ 二、项目结构设计

```
private-llm-platform/
├── src/
│   └── agent_platform/
│       ├── __init__.py
│       ├── core/
│       │   ├── graph.py                # LangGraph 主流程定义
│       │   ├── state.py                # State 定义（TypedDict / Pydantic）
│       │   └── planner.py              # 规划器（决定是否调用大模型）
│       ├── agents/
│       │   ├── rag_agent.py            # RAG 流程
│       │   ├── tool_call_agent.py      # 工具调用流程
│       │   └── chat_agent.py           # 普通对话流程
│       ├── tools/
│       │   ├── database_tool.py        # 查询数据库
│       │   ├── search_tool.py          # 内部搜索引擎
│       │   ├── calculator.py           # 数学计算
│       │   └── tool_registry.py        # 工具注册中心
│       ├── models/
│       │   ├── local_classifier.py     # 小模型：意图识别
│       │   ├── ner_model.py            # 命名实体识别
│       │   └── embeddings.py           # 向量化服务（Sentence-BERT）
│       ├── llms/
│       │   ├── external_api.py         # 统一封装大模型 API
│       │   └── fallback.py             # 降级策略
│       ├── api/
│       │   ├── v1/
│       │   │   ├── routes.py           # FastAPI 接口
│       │   │   └── schemas.py
│       ├── config/
│       │   ├── settings.py             # 配置加载
│       │   └── logging_config.py
│       └── main.py                     # 启动入口
│
├── models-local/                       # 本地小模型权重（gitignore）
│   ├── intent-bert-base/
│   └── sentence-bert-chinese/
│
├── data/
│   └── knowledge/                      # 私有知识库（用于 RAG）
│       └── docs/
│
├── scripts/
│   ├── download_models.py              # 下载小模型
│   ├── build_vector_db.py              # 构建向量数据库
│   └── serve.py                        # 启动脚本
│
├── configs/
│   ├── settings.yaml                   # 多环境配置
│   └── prompts/                        # 提示词模板
│       └── system_prompt.jinja2
│
├── requirements.txt
├── pyproject.toml
├── Dockerfile                          # 支持 GPU/CPU 部署
└── README.md
```
## 三、模型包和环境包下载：
### 环境包下载路径

~~Python包下载路径：ftp://22.11.172.50/Software/pythonlib/~~
~~账户：rjzxwhftp~~
~~密码：Whfzx#2024$Ftp~~

~~/Software/pythonlib/新一代客服/langgraph~~

smb://22.11.175.47/武汉分中心开发部/远程服务智能化提升项目组/06-软件包/langgraph-backend

/22.11.175.47/武汉分中心开发部/远程服务智能化提升项目组/06-软件包/langgraph-backend

### 模型包下载路径：

smb://22.11.175.47/武汉分中心开发部/远程服务智能化提升项目组/07-模型文件

- structbert-emotion模型：
解压后放在根目录下的models-local文件夹下

-ner模型：
解压后放在根目录下的models-local文件夹下

## 四、模型调用
在项目根目录所在目录执行：
```
uvicorn langgraph-backend.main:app --host 0.0.0.0 --port 8000
```

## 五、示例调用（修改ip和端口）
情感、意图识别. 
```
curl --request POST \
  --url http://127.0.0.1:16110/v1/user-conversation/intent-emotion-detection \
  --header 'content-type: application/json' \
  --data '{
  "reqHeader": {},
  "reqBody": {
    "message": "你们是不是骗子，做的东西这么难用",
    "threshold": 0.5
  }
}'
```

ner识别
```
curl --request POST \
  --url http://127.0.0.1:16110/v1/chat/completions \
  --header 'content-type: application/json' \
  --data '{
"query":"我是张三，家住北京",
  "user_id":"12345"
}'
```

```
# LangGraph Backend

基于 FastAPI 和 LangGraph 的智能对话代理平台后端服务。

## 项目结构

```
.
├── src/                    # 源代码目录
│   ├── __init__.py
│   ├── main.py            # 应用入口点
│   ├── api/               # API路由
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── routes.py
│   │       ├── schemas.py
│   │       └── baseSchema.py
│   ├── config/            # 配置文件
│   │   ├── __init__.py
│   │   ├── settings.py
│   │   └── logging_config.py
│   ├── core/              # 核心业务逻辑
│   │   ├── __init__.py
│   │   └── sentiment_analyzer.py
│   ├── data/              # 数据文件
│   │   ├── __init__.py
│   │   └── category_centroids.json
│   └── models/            # 模型相关代码
│       ├── __init__.py
│       ├── compute_intent_vectors.py
│       └── emotion_classifier_model.py
├── models-local/          # 本地模型文件（不纳入版本控制）
├── main.py               # 项目主入口文件
├── start_server.sh       # 启动脚本
├── .gitignore
└── README.md
```

## 快速开始

### 环境准备

1. Python 3.9+
2. 安装依赖：
```bash
pip install fastapi uvicorn transformers torch scikit-learn
```

### 启动服务

方法一：使用启动脚本
```bash
./start_server.sh
```

方法二：直接运行
```bash
python main.py
```

方法三：使用uvicorn命令
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

服务将在 `http://localhost:8000` 启动。

## API 文档

启动服务后，可通过以下地址访问API文档：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 主要功能

- 情感分析
- 意图识别
- 命名实体识别
- 对话状态管理

## 配置说明

配置文件位于 `src/config/settings.py`，可根据需要调整相关参数。

## 开发指南

### 代码规范

- 遵循PEP 8编码规范
- 使用类型注解
- 编写单元测试

### 目录说明

- `src/api/`: API路由和数据模型定义
- `src/config/`: 配置文件和日志设置
- `src/core/`: 核心业务逻辑实现
- `src/data/`: 静态数据文件
- `src/models/`: 机器学习模型相关代码

## 注意事项

1. `models-local/` 目录包含大型模型文件，不纳入版本控制
2. 生产环境建议使用专业的WSGI服务器如Gunicorn
3. 敏感配置应通过环境变量管理
