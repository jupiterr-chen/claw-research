# src/collectors/financials_ak.py
"""
akshare 港股财务数据采集器。

用于补充 yfinance 对港股财务数据覆盖不足的问题。
akshare 开源免费，无需账号，港股财务数据覆盖较完整。

参考文档：https://www.akshare.xyz/data/stock/stock_hk.html

TODO（第一阶段实现）：
  [ ] 确认 akshare 接口：stock_financial_hk_report_em 或同类接口
  [ ] 实现字段映射（akshare 字段名 → FinancialStatement schema）
  [ ] 处理港股 ticker 格式（"00700.HK" → "00700"）
  [ ] 添加单元测试 tests/test_financials_ak.py
"""
from __future__ import annotations

from typing import Any

from src.collectors.base import BaseCollector, CollectorError
from src.utils.logger import logger


class AkshareHKCollector(BaseCollector):
    """
    基于 akshare 的港股财务数据采集器。

    使用示例：
        collector = AkshareHKCollector()
        data = collector.fetch("00700.HK")
    """

    name = "akshare_hk"
    delay = 2.0   # akshare 频率较敏感，间隔适当拉长

    @staticmethod
    def normalize_ticker(ticker: str) -> str:
        """
        将标准港股代码转为 akshare 格式。

        "00700.HK" → "00700"
        "9988.HK"  → "09988"
        """
        code = ticker.replace(".HK", "").replace(".hk", "")
        return code.zfill(5)

    def fetch(self, ticker: str, **kwargs) -> dict[str, Any]:
        """
        采集港股财务数据。

        Args:
            ticker: 港股代码，如 "00700.HK"

        Returns:
            包含财务报表数据的字典

        Raises:
            CollectorError: 数据获取失败时
        """
        # TODO: 实现采集逻辑
        # import akshare as ak
        # hk_code = self.normalize_ticker(ticker)
        # df = ak.stock_financial_hk_report_em(stock=hk_code, symbol="年报", indicator="...")
        # ...
        raise NotImplementedError("AkshareHKCollector.fetch() 待实现")

    def save_to_db(self, ticker: str, data: dict[str, Any]) -> None:
        """写入数据库，TODO 实现"""
        raise NotImplementedError("save_to_db() 待实现")
