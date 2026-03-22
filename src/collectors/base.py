# src/collectors/base.py
"""
采集器基类。

所有具体采集器继承此类，统一实现：
- 请求限速与重试
- 缓存管理
- 错误处理与日志
"""
from __future__ import annotations

import time
from abc import ABC, abstractmethod
from typing import Any

from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import requests

from src.utils.config import settings
from src.utils.logger import logger


class CollectorError(Exception):
    """采集器通用异常。"""
    pass


class BaseCollector(ABC):
    """
    所有数据采集器的基类。

    子类必须实现：
        fetch(ticker: str, **kwargs) -> Any
    """

    name: str = "base"          # 子类覆盖，用于日志标识
    delay: float = settings.fetch_delay_seconds

    def __init__(self):
        self._last_request_time: float = 0.0

    def _throttle(self) -> None:
        """请求限速：确保两次请求间隔不低于 self.delay。"""
        elapsed = time.monotonic() - self._last_request_time
        if elapsed < self.delay:
            time.sleep(self.delay - elapsed)
        self._last_request_time = time.monotonic()

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception_type((requests.RequestException, CollectorError)),
        reraise=True,
    )
    def _fetch_with_retry(self, ticker: str, **kwargs) -> Any:
        """带重试的 fetch 包装，子类通过 fetch() 实现具体逻辑。"""
        self._throttle()
        logger.debug("[{}] 采集 {}", self.name, ticker)
        return self.fetch(ticker, **kwargs)

    @abstractmethod
    def fetch(self, ticker: str, **kwargs) -> Any:
        """
        采集单个股票数据。子类实现此方法。

        Args:
            ticker: 股票代码
            **kwargs: 采集器特定参数

        Returns:
            采集到的原始数据（dict / DataFrame / list 等）

        Raises:
            CollectorError: 采集失败时抛出
        """
        ...

    def fetch_batch(self, tickers: list[str], **kwargs) -> dict[str, Any]:
        """
        批量采集多个股票数据。

        返回 {ticker: result} 字典；单个失败不中断整批，记录错误后继续。
        """
        results: dict[str, Any] = {}
        for ticker in tickers:
            try:
                results[ticker] = self._fetch_with_retry(ticker, **kwargs)
                logger.info("[{}] ✓ {}", self.name, ticker)
            except Exception as e:
                logger.error("[{}] ✗ {} — {}", self.name, ticker, e)
                results[ticker] = None
        return results
