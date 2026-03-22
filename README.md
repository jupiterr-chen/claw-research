# 科技 AI 头部公司投研系统

针对美港股科技巨头的系统化投研平台，整合自动化数据采集、多维估值模型与风险监控。

## 项目状态

| 阶段 | 内容 | 状态 |
|------|------|------|
| 第一阶段 | 基础设施：数据采集 + 存储层 | 🔧 进行中 |
| 第二阶段 | 分析框架：估值模型 + 护城河评估 | ⏳ 待开始 |
| 第三阶段 | 自动化：报告生成 + 监控仪表板 | ⏳ 待开始 |
| 第四阶段 | 迭代优化 | ⏳ 持续 |

## 目录结构

```
research/
├── config/                  # 配置文件（数据库、API Keys、目标公司）
├── data/
│   ├── raw/                 # 原始采集数据（只写不改）
│   │   ├── financials/      # 财务报表数据
│   │   ├── filings/         # SEC/港交所监管文件
│   │   ├── patents/         # 专利数据
│   │   ├── news/            # 新闻与舆情数据
│   │   └── supply_chain/    # 供应链情报数据
│   ├── processed/           # 清洗后的结构化数据
│   └── cache/               # API 响应缓存（避免重复请求）
├── src/
│   ├── collectors/          # 数据采集模块（每类数据源一个文件）
│   ├── storage/             # 数据库 ORM 与存储接口
│   ├── models/              # 估值模型与分析引擎（第二阶段）
│   └── utils/               # 公共工具：日志、重试、日期处理
├── scripts/                 # 一次性运行脚本（初始化、数据回填等）
├── tests/                   # 单元测试与集成测试
├── notebooks/               # Jupyter 探索性分析
├── reports/
│   ├── company/             # 单公司深度报告
│   └── themes/              # 主题研究（如 LLM 商业化路径）
├── dashboard/               # Plotly Dash 监控仪表板（第三阶段）
├── presentations/           # 投资建议演示文稿
└── docs/                    # 技术文档
```

## 快速开始

```bash
# 1. 克隆仓库
git clone git@github.com:jupiterr-chen/claw-research.git
cd claw-research

# 2. 创建虚拟环境
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置环境变量
cp config/.env.example config/.env
# 编辑 config/.env，填入 API Keys

# 5. 初始化数据库
python scripts/init_db.py

# 6. 首次数据采集（目标公司列表）
python scripts/fetch_all.py
```

## 目标公司

### 美股

| Ticker | 公司 | 核心定位 |
|--------|------|----------|
| NVDA | NVIDIA | AI 芯片领导者 |
| GOOGL | Alphabet | AI 研究 + 云平台 + 搜索 |
| MSFT | Microsoft | 云平台 + 生产力 AI |
| AMZN | Amazon | 云基础设施 + AI 服务 |
| TSM | 台积电 | 先进制程代工领导者 |

### 港股

| Ticker | 公司 | 核心定位 |
|--------|------|----------|
| 00700.HK | 腾讯控股 | 社交 + 云 + 游戏 |
| 09988.HK | 阿里巴巴 | 电商 + 云计算 |
| 01810.HK | 小米集团 | 消费电子 + IoT |
| 03690.HK | 美团 | O2O + 自动驾驶 |
| 09888.HK | 百度 | 搜索 + AI + 自动驾驶 |

## 技术栈

详见 [docs/tech-stack.md](docs/tech-stack.md)

## 数据源

详见 [docs/data-sources.md](docs/data-sources.md)

## 开发规范

详见 [docs/contributing.md](docs/contributing.md)
