# 技术选型说明

## 总体原则

- **轻量优先**：第一阶段避免引入重型框架，以 Python 标准库 + 成熟小包为主
- **可观测**：每一层都有清晰的日志和错误追踪
- **可迁移**：存储层抽象为接口，后期可无缝切换数据库
- **离线友好**：所有 API 响应强制缓存，支持离线复现分析

---

## 第一层：数据采集

| 职责 | 选型 | 备注 |
|------|------|------|
| 美股财务数据 | `yfinance` | 免费，覆盖基础财报 + 历史行情 |
| 港股财务数据 | `yfinance` + 富途 OpenAPI | yfinance 对港股覆盖有限，富途补充 |
| SEC 监管文件 | `sec-edgar-downloader` | 官方 EDGAR API，免费无限 |
| 港交所披露 | `requests` + 披露易 API | 手动解析 XML/JSON |
| 新闻舆情 | `newsapi-python` | 免费层每日 100 次，够用 |
| Google 趋势 | `pytrends` | 无需 Key，注意频率限制 |
| HTTP 通用抓取 | `requests` + `httpx` | httpx 支持异步，用于批量场景 |
| HTML 解析 | `beautifulsoup4` | 静态页面解析 |
| 请求重试/限速 | `tenacity` + `ratelimit` | 统一重试策略，避免封禁 |
| 缓存 | `requests-cache` | 透明 HTTP 缓存，SQLite 后端 |

> **港股数据补充说明**：yfinance 对港股的财务数据（尤其是季度细分）覆盖不稳定。
> 建议富途 OpenAPI（需开户）作为主力，yfinance 作为兜底。
> 若不希望依赖券商账号，可考虑 akshare（开源，港股覆盖较好）。

---

## 第二层：数据存储

| 职责 | 选型 | 备注 |
|------|------|------|
| 主数据库（结构化） | `PostgreSQL 16` | 生产首选；本地开发可用 SQLite |
| ORM | `SQLAlchemy 2.x` | 统一 ORM，支持 PostgreSQL / SQLite 切换 |
| 数据库迁移 | `Alembic` | 配套 SQLAlchemy，版本控制 schema 变更 |
| 时序数据扩展 | `TimescaleDB`（PostgreSQL 插件）| 行情/指标时序查询性能提升 10x+ |
| 本地开发替代 | `SQLite` | 零配置，schema 与 PG 保持一致 |
| 数据验证 | `pydantic v2` | 入库前的数据结构校验，防脏数据 |
| 连接池 | SQLAlchemy 内置 | 默认 5 连接，够用 |

### 数据库选择策略

```
本地开发/测试  →  SQLite（config/.env 中 DB_TYPE=sqlite）
生产/团队协作  →  PostgreSQL（config/.env 中 DB_TYPE=postgresql）
```

ORM 层完全屏蔽两者差异，切换只需改一行配置。

---

## 第三层：数据处理与分析（第二阶段）

| 职责 | 选型 |
|------|------|
| 数据处理 | `pandas` + `numpy` |
| 时序预测 | `prophet` / `statsmodels` |
| NLP / 情感分析 | `spacy` + `nltk` |
| 机器学习 | `scikit-learn` |
| 关系网络图 | `networkx` |

---

## 第四层：可视化与输出（第三阶段）

| 职责 | 选型 |
|------|------|
| 静态图表 | `matplotlib` + `seaborn` |
| 交互式图表 | `plotly` |
| 监控仪表板 | `Dash`（基于 plotly） |
| 报告生成 | `Jinja2` 模板 → PDF |

---

## 工程支撑

| 职责 | 选型 |
|------|------|
| 运行时环境 | Python 3.11+ |
| 依赖管理 | `pip` + `requirements.txt`（分 base/dev/prod） |
| 代码格式化 | `ruff` |
| 类型检查 | `mypy`（渐进式引入） |
| 日志 | `loguru`（比 logging 更友好） |
| 任务调度（后期）| `APScheduler` |
| 版本控制 | Git，主分支 `main`，功能分支 `feature/xxx` |
| 环境变量 | `python-dotenv`，从 `config/.env` 加载 |

---

## 为什么不用 X

**为什么不用 Airflow？**
阶段一数据量不大，APScheduler 嵌入进程即可，无需独立的任务编排平台。等数据源超过 20 个再考虑迁移。

**为什么不用 MongoDB？**
财务数据有强 schema（固定字段、固定类型），关系型数据库的约束和 JOIN 更合适。NoSQL 在这里没有优势。

**为什么不用 Redis？**
缓存层用 `requests-cache`（SQLite 后端）已足够。Redis 在多进程/分布式场景才有必要。

**为什么不用 FastAPI 暴露接口？**
当前是单人/小团队内部工具，直接调用 Python 模块即可，不需要 HTTP 层的复杂度。
