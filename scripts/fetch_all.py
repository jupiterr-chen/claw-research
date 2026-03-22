# scripts/fetch_all.py
"""
全量数据采集脚本。

从 companies 表读取目标公司，依次采集：
1. 财务数据（yfinance / akshare）
2. SEC 监管文件（仅美股）
3. 新闻舆情（如配置了 NEWS_API_KEY）

运行：
    python scripts/fetch_all.py               # 采集所有公司
    python scripts/fetch_all.py --ticker NVDA  # 只采集指定公司
    python scripts/fetch_all.py --skip-news    # 跳过新闻采集（节省 API 配额）

TODO（第一阶段实现）：
  [ ] 实现采集器调用逻辑（各 collector.fetch_batch）
  [ ] 命令行参数解析（argparse）
  [ ] 采集进度持久化（支持断点续采）
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.config import settings
from src.utils.logger import logger, setup_logger
from src.storage.database import get_session
from src.storage.models import Company


def get_target_tickers(priority_max: int = 2, ticker_filter: str | None = None) -> list[str]:
    """从数据库读取目标公司 ticker 列表。"""
    with get_session() as session:
        query = session.query(Company.ticker, Company.is_hk)
        if ticker_filter:
            query = query.filter(Company.ticker == ticker_filter)
        else:
            query = query.filter(Company.priority <= priority_max)
        return [(row.ticker, row.is_hk) for row in query.all()]


def main():
    setup_logger(settings.log_level)
    logger.info("开始全量数据采集...")

    # TODO: 解析命令行参数
    # TODO: 初始化各采集器
    # TODO: 循环采集，记录成功/失败

    logger.warning("fetch_all.py 尚未实现，请先完成各 Collector 的 fetch() 方法")


if __name__ == "__main__":
    main()
