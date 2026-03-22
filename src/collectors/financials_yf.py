# src/collectors/financials_yf.py
"""
yfinance 财务数据采集器（美股主力 + 港股兜底）。

采集内容：
- 损益表（年度 + 季度）
- 资产负债表
- 现金流量表
- 公司基本信息快照
- 日K行情历史

TODO（第一阶段实现）：
  [ ] 实现 fetch() 核心逻辑
  [ ] 实现字段映射到 FinancialStatement ORM 模型
  [ ] 实现入库写入逻辑（upsert）
  [ ] 添加单元测试 tests/test_financials_yf.py
"""
from __future__ import annotations

from typing import Any

from src.collectors.base import BaseCollector, CollectorError
from src.utils.logger import logger


class YFinanceCollector(BaseCollector):
    """
    基于 yfinance 的财务数据采集器。

    使用示例：
        collector = YFinanceCollector()
        data = collector.fetch("NVDA", period="5y")
        # data = {
        #   "financials": pd.DataFrame,
        #   "balance_sheet": pd.DataFrame,
        #   "cashflow": pd.DataFrame,
        #   "info": dict,
        #   "history": pd.DataFrame,
        # }
    """

    name = "yfinance"

    def fetch(self, ticker: str, period: str = "5y") -> dict[str, Any]:
        """
        采集单只股票的完整财务数据。

        Args:
            ticker: 股票代码，如 "NVDA"、"00700.HK"
            period: 历史行情周期，如 "1y"/"3y"/"5y"

        Returns:
            包含 financials/balance_sheet/cashflow/info/history 的字典

        Raises:
            CollectorError: ticker 无效或 API 返回空数据时
        """
        # TODO: 实现采集逻辑
        # import yfinance as yf
        # stock = yf.Ticker(ticker)
        # ...
        raise NotImplementedError("YFinanceCollector.fetch() 待实现")

    def save_to_db(self, ticker: str, data: dict[str, Any]) -> None:
        """
        将采集结果写入数据库。

        TODO: 实现 upsert 逻辑（有则更新，无则插入）
        """
        raise NotImplementedError("save_to_db() 待实现")
