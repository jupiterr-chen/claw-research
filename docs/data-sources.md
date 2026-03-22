# 数据源说明

## 优先级分级

按照方法论文档，数据源分三级。**第一阶段只实现 L1 级**，L2/L3 逐步接入。

---

## L1 级（第一阶段必须）

### 1. 财务数据 — yfinance

- **接口**：`yfinance` Python 库
- **覆盖**：历史行情、损益表、资产负债表、现金流量表、公司基本信息
- **频率限制**：非官方 API，建议请求间隔 ≥ 1s，批量请求加缓存
- **港股局限**：季度财务数据覆盖不稳定，见下方港股补充方案

**采集字段**：
```
financials     → 收入、毛利、研发支出、营业利润
balance_sheet  → 总资产、现金、债务
cashflow       → 经营/投资/融资现金流、自由现金流
info           → 市值、PE、PS、员工数、行业分类
history        → 日K行情（OHLCV）
```

### 2. 监管文件 — SEC EDGAR

- **接口**：`sec-edgar-downloader` + EDGAR REST API
- **文件类型**：10-K（年报）、10-Q（季报）、8-K（重大事项）、DEF 14A（委托书）
- **频率限制**：官方要求 User-Agent 中包含联系信息，请求间隔 ≥ 0.1s
- **覆盖范围**：仅美股上市公司

**重点关注内容**：
- 10-K Risk Factors 章节（风险提示变化）
- Management Discussion & Analysis（管理层讨论）
- 研发支出明细

### 3. 港股财务数据 — 补充方案

由于 yfinance 对港股财务数据覆盖有限，按以下优先顺序选择：

| 方案 | 工具 | 前提条件 | 数据质量 |
|------|------|----------|----------|
| 方案 A（推荐）| 富途 OpenAPI | 需富途账号 | ⭐⭐⭐⭐⭐ |
| 方案 B | `akshare` | 无需账号，开源 | ⭐⭐⭐⭐ |
| 方案 C（兜底）| 港交所披露易 XML | 无需账号 | ⭐⭐⭐ |

> **当前选型**：暂用 `akshare` 作为港股数据主力（方案B），待确认富途账号可用性后切换方案A。

---

## L2 级（第二阶段补充）

### 新闻舆情 — News API

- **接口**：`newsapi-python`
- **免费限制**：100 请求/天，历史数据仅 1 个月
- **用途**：监控目标公司重大新闻，辅助情感评分

### Google 趋势 — pytrends

- **接口**：`pytrends`（非官方，逆向 Google Trends）
- **用途**：追踪关键词搜索热度（如"NVIDIA H100"、"ChatGPT API"）
- **注意**：频繁请求会触发 429，建议每次查询间隔 ≥ 60s

### 专利数据

- **接口**：Google Patents 网页抓取 / PatentScope API
- **用途**：评估专利壁垒护城河
- **采集节奏**：季度采集，非实时

---

## L3 级（第三阶段或按需）

| 数据源 | 工具 | 用途 |
|--------|------|------|
| GitHub 活动 | GitHub REST API | 开发者生态活跃度 |
| Stack Overflow | Stack Exchange API | 技术框架热度 |
| 财报电话会议文本 | Motley Fool / Seeking Alpha 抓取 | NLP 情感分析 |
| 半导体设备出货 | SEMI.org（付费） | 芯片周期判断 |

---

## 缓存策略

所有 HTTP 请求通过 `requests-cache` 统一缓存：

```
cache/
├── yfinance.sqlite     # 财务数据缓存，TTL 24h
├── edgar.sqlite        # 监管文件缓存，TTL 7d
└── news.sqlite         # 新闻缓存，TTL 1h
```

**TTL 设计原则**：
- 历史财务数据（已发布）→ TTL 7 天（数据不变，长缓存减少请求）
- 实时行情 → TTL 1 小时（盘中频繁变化）
- 新闻 → TTL 1 小时
- 监管文件 → TTL 7 天

---

## API Key 管理

所有 Key 存储在 `config/.env`，**绝不提交到 Git**（`.gitignore` 已配置）。

```bash
# config/.env.example（可提交，作为模板）
NEWS_API_KEY=your_key_here
FUTU_APP_ID=your_app_id_here
FUTU_APP_SECRET=your_secret_here

# config/.env（本地实际配置，不提交）
NEWS_API_KEY=sk-xxxxxxxx
```
