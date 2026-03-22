# 开发规范

## 分支策略

```
main          ← 稳定版本，只接受 PR 合并
feature/xxx   ← 功能开发分支
fix/xxx       ← Bug 修复分支
data/xxx      ← 数据相关调整
```

## 提交信息规范

参考 Conventional Commits：

```
feat: 新增 yfinance 财务数据采集器
fix: 修复港股 ticker 格式解析问题
data: 更新目标公司配置列表
refactor: 重构数据库连接池逻辑
docs: 补充 data-sources.md 港股说明
chore: 更新 requirements.txt
```

## 代码风格

- 格式化：`ruff format`
- Lint：`ruff check`
- 所有函数需有类型注解和 docstring

```python
def fetch_financials(ticker: str, period: str = "5y") -> dict:
    """
    获取指定股票的财务报表数据。

    Args:
        ticker: 股票代码，如 "NVDA" 或 "00700.HK"
        period: 历史数据周期，支持 "1y"/"3y"/"5y"

    Returns:
        包含 financials/balance_sheet/cashflow/info 的字典

    Raises:
        DataFetchError: 当 API 请求失败或返回数据为空时
    """
```

## 数据目录规范

- `data/raw/`：**只写不改**，采集的原始数据永久保留
- `data/processed/`：由 ETL 脚本生成，可重新生成
- `data/cache/`：临时缓存，可随时清空

## 环境变量

- 永远不要在代码中硬编码 API Key
- 使用 `from src.utils.config import settings` 访问配置
- 新增配置项时同步更新 `config/.env.example`

## 测试

```bash
# 运行所有测试
pytest tests/

# 运行单个模块测试
pytest tests/test_collectors.py -v

# 测试覆盖率
pytest --cov=src tests/
```

采集器测试使用 mock，不真实调用 API（避免消耗配额）。
