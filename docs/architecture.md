# 系统架构与实现状态

> 本文档是代码框架的「导读地图」，描述每个模块的职责、当前状态和待实现内容。
> check 代码时请以本文档为索引。

---

## 整体架构

```
┌─────────────────────────────────────────────────────────────────┐
│                         数据采集层（第一阶段）                       │
│                                                                  │
│  yfinance        akshare          SEC EDGAR        News API      │
│  (美股财务)      (港股财务)        (监管文件)        (新闻舆情)      │
│      ↓               ↓                ↓                ↓         │
│  YFinanceCollector  AkshareHKCollector  EdgarFilingsCollector   NewsCollector │
│                  ↑ 继承自 BaseCollector（限速/重试/日志）              │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│                         数据存储层（第一阶段）                       │
│                                                                  │
│  SQLAlchemy ORM   →   companies / financial_statements /        │
│                        company_info / price_history /           │
│                        filings / news_articles                  │
│                                                                  │
│  SQLite（开发）  /  PostgreSQL（生产）  ← 一行配置切换              │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│                    分析引擎层（第二阶段，占位）                        │
│  估值模型 / 护城河评估 / 风险矩阵 / NLP情感分析                       │
└─────────────────────────────────────────────────────────────────┘
```

---

## 模块状态总览

| 路径 | 职责 | 状态 | 备注 |
|------|------|------|------|
| `src/utils/config.py` | 配置加载（pydantic-settings） | ✅ 完整 | |
| `src/utils/logger.py` | 日志初始化（loguru） | ✅ 完整 | |
| `src/storage/models.py` | ORM 数据模型（6张表） | ✅ 完整 | |
| `src/storage/database.py` | 引擎/Session 管理 | ✅ 完整 | |
| `src/collectors/base.py` | 采集器基类（限速/重试） | ✅ 完整 | |
| `src/collectors/financials_yf.py` | yfinance 财务采集 | 🔧 骨架 | `fetch()` 待实现 |
| `src/collectors/financials_ak.py` | akshare 港股采集 | 🔧 骨架 | `fetch()` 待实现 |
| `src/collectors/filings_edgar.py` | SEC 文件下载 | 🔧 骨架 | `fetch()` 待实现 |
| `src/collectors/news.py` | 新闻舆情采集 | 🔧 骨架 | `fetch()` 待实现 |
| `scripts/init_db.py` | 数据库初始化 + 公司同步 | ✅ 完整 | 可直接运行 |
| `scripts/fetch_all.py` | 全量采集入口 | 🔧 骨架 | 依赖各 collector 完成后实现 |
| `tests/test_storage.py` | 存储层单元测试 | ✅ 完整 | 可直接运行 |
| `tests/test_collectors.py` | 采集器单元测试 | ✅ 框架 | 实现 fetch() 后补充 mock 测试 |
| `config/companies.yaml` | 目标公司配置（10家） | ✅ 完整 | |
| `config/collector_settings.yaml` | 采集器行为参数 | ✅ 完整 | |
| `config/.env.example` | 环境变量模板 | ✅ 完整 | 复制为 .env 后填入 Key |

---

## 数据库 Schema

### companies
目标公司注册表，从 `config/companies.yaml` 同步。

```
ticker (unique) | name | exchange | sector | value_chain_position | priority | is_hk
```

### financial_statements
损益表 / 资产负债表 / 现金流量表核心字段。

```
ticker + statement_type + period_end (unique)
→ revenue, gross_profit, r_and_d_expense, net_income, ebitda
→ total_assets, total_debt, cash_and_equivalents
→ operating_cash_flow, capex, free_cash_flow
→ raw_json (完整原始数据备份)
```

### company_info
估值倍数与运营指标快照，每日覆盖写入。

```
ticker + snapshot_date (unique)
→ market_cap, enterprise_value, pe_ratio, ps_ratio, pb_ratio
→ gross_margin, operating_margin, r_and_d_pct, employee_count
```

### price_history
日K行情，用于计算收益率、波动率。

```
ticker + date (unique) → open, high, low, close, volume, adj_close
```

### filings
SEC/港交所文件元数据（实际文件下载到 `data/raw/filings/`）。

```
ticker + filing_type + filing_date (unique) → local_path, accession_number
```

### news_articles
新闻摘要，不存全文（版权）。

```
ticker + url (unique) → title, description, source, published_at, sentiment_score
```

---

## 关键设计决策

### 1. SQLite ↔ PostgreSQL 无缝切换
`config/.env` 中设置 `DB_TYPE=sqlite` 或 `DB_TYPE=postgresql`，`settings.database_url` 自动生成对应连接串，ORM 层无需改动。

### 2. 采集器继承结构
```
BaseCollector（限速/重试/日志）
    ├── YFinanceCollector     美股财务
    ├── AkshareHKCollector    港股财务
    ├── EdgarFilingsCollector SEC文件
    └── NewsCollector         新闻舆情
```
`fetch()` 是纯业务逻辑，重试由基类 `_fetch_with_retry()` 包装，子类无需关心。

### 3. raw_json 设计
每条财务记录保留完整的原始 JSON（`raw_json` 字段），确保：
- 字段映射逻辑变更后可重新解析，无需重新采集
- 研究时可追溯原始数据

### 4. 港股数据策略
- 主力：`akshare`（开源，无需账号）
- 行情备用：`yfinance`（港股 `.HK` 后缀格式）
- 后期可替换为富途 OpenAPI（更高质量，需开户）

---

## 第一阶段待实现清单

完成以下 TODO 后，第一阶段即可收尾：

**核心（必须）**
- [ ] `YFinanceCollector.fetch()` —— 调用 yfinance，字段映射到 ORM，upsert 写库
- [ ] `AkshareHKCollector.fetch()` —— 确认 akshare 港股接口，字段映射，upsert 写库
- [ ] `EdgarFilingsCollector.fetch()` —— 调用 sec-edgar-downloader，保存本地路径到 Filing 表
- [ ] `scripts/fetch_all.py` —— 串联三个采集器，命令行参数，断点续采

**可选（第一阶段完善）**
- [ ] `NewsCollector.fetch()` —— News API 调用（依赖 API Key，可后置）
- [ ] Alembic 初始化迁移文件（`alembic revision --autogenerate`）
- [ ] `requests-cache` 集成到 `YFinanceCollector`/`NewsCollector`

---

## 本地验证步骤

```bash
# 1. 安装依赖
pip install -r requirements-dev.txt

# 2. 复制环境变量（暂时不需要填 API Key，SQLite 默认无需配置）
cp config/.env.example config/.env

# 3. 初始化数据库（建表 + 同步10家公司）
python scripts/init_db.py

# 4. 运行现有测试（存储层全部 pass，采集器测试确认 NotImplementedError 占位正常）
pytest tests/ -v
```

预期输出：`test_storage.py` 5项全绿，`test_collectors.py` 3项全绿（含 NotImplementedError 断言）。
