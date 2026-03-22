# tests/test_collectors.py
"""
采集器单元测试（使用 mock，不真实调用 API）。

运行：
    pytest tests/test_collectors.py -v
"""
from __future__ import annotations

import pytest
from unittest.mock import patch, MagicMock

from src.collectors.base import BaseCollector, CollectorError
from src.collectors.financials_yf import YFinanceCollector
from src.collectors.financials_ak import AkshareHKCollector


# ── 基类测试 ─────────────────────────────────────────────────────

class ConcreteCollector(BaseCollector):
    """用于测试基类的最小实现。"""
    name = "test"

    def fetch(self, ticker: str, **kwargs):
        return {"ticker": ticker, "data": "mock"}


class TestBaseCollector:
    def test_fetch_returns_data(self):
        collector = ConcreteCollector()
        result = collector.fetch("NVDA")
        assert result["ticker"] == "NVDA"

    def test_fetch_batch_returns_dict(self):
        collector = ConcreteCollector()
        result = collector.fetch_batch(["NVDA", "GOOGL"])
        assert "NVDA" in result
        assert "GOOGL" in result

    def test_fetch_batch_continues_on_error(self):
        """单个 ticker 失败不应中断整批采集。"""
        call_count = 0

        class FlakyCollector(BaseCollector):
            name = "flaky"
            delay = 0

            def fetch(self, ticker: str, **kwargs):
                nonlocal call_count
                call_count += 1
                if ticker == "BAD":
                    raise CollectorError("模拟失败")
                return {"ticker": ticker}

        collector = FlakyCollector()
        result = collector.fetch_batch(["NVDA", "BAD", "GOOGL"])
        assert result["NVDA"] is not None
        assert result["BAD"] is None
        assert result["GOOGL"] is not None
        assert call_count == 3


# ── yfinance 采集器测试 ───────────────────────────────────────────

class TestYFinanceCollector:
    def test_fetch_not_implemented_yet(self):
        """确认 fetch() 尚未实现（TODO 阶段占位）。"""
        collector = YFinanceCollector()
        with pytest.raises(NotImplementedError):
            collector.fetch("NVDA")

    # TODO: 实现后替换为 mock 测试
    # @patch("src.collectors.financials_yf.yf.Ticker")
    # def test_fetch_returns_financial_data(self, mock_ticker):
    #     mock_stock = MagicMock()
    #     mock_stock.financials = pd.DataFrame(...)
    #     mock_ticker.return_value = mock_stock
    #     collector = YFinanceCollector()
    #     result = collector.fetch("NVDA")
    #     assert "financials" in result


# ── akshare 港股采集器测试 ────────────────────────────────────────

class TestAkshareHKCollector:
    def test_normalize_ticker(self):
        assert AkshareHKCollector.normalize_ticker("00700.HK") == "00700"
        assert AkshareHKCollector.normalize_ticker("9988.HK") == "09988"
        assert AkshareHKCollector.normalize_ticker("01810.HK") == "01810"

    def test_fetch_not_implemented_yet(self):
        collector = AkshareHKCollector()
        with pytest.raises(NotImplementedError):
            collector.fetch("00700.HK")
