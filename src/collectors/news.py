# src/collectors/news.py
"""
新闻舆情采集器（基于 News API）。

采集内容：
- 目标公司相关新闻标题、摘要、来源、发布时间
- 不存全文（版权限制），只存摘要和链接

限制：
- News API 免费层：100 请求/天，历史数据最多 1 个月
- 建议每天只跑一次，覆盖所有目标公司

TODO（第一阶段实现）：
  [ ] 实现 fetch() 调用 newsapi-python
  [ ] 去重逻辑（同一 URL 不重复入库）
  [ ] 批量查询优化（多关键词合并为一次请求）
  [ ] 添加测试 tests/test_news.py
"""
from __future__ import annotations

from typing import Any

from src.collectors.base import BaseCollector, CollectorError
from src.utils.config import settings
from src.utils.logger import logger


class NewsCollector(BaseCollector):
    """
    News API 新闻采集器。

    使用示例：
        collector = NewsCollector()
        articles = collector.fetch("NVDA", company_name="NVIDIA", lookback_days=7)
        # articles = [
        #   {"title": "...", "description": "...", "url": "...", "published_at": "..."},
        #   ...
        # ]
    """

    name = "newsapi"
    delay = 1.0

    def fetch(
        self,
        ticker: str,
        company_name: str = "",
        lookback_days: int = 30,
        **kwargs,
    ) -> list[dict[str, Any]]:
        """
        采集目标公司相关新闻。

        Args:
            ticker: 股票代码（用于构建查询关键词）
            company_name: 公司名称（用于构建查询关键词）
            lookback_days: 向前追溯天数

        Returns:
            新闻文章列表，每条包含 title/description/url/source/published_at

        Raises:
            CollectorError: API Key 无效或请求配额耗尽时
        """
        if not settings.news_api_key:
            raise CollectorError("NEWS_API_KEY 未配置，请在 config/.env 中设置")

        # TODO: 实现采集逻辑
        # from newsapi import NewsApiClient
        # newsapi = NewsApiClient(api_key=settings.news_api_key)
        # query = f'"{company_name}" OR "{ticker}"'
        # response = newsapi.get_everything(q=query, ...)
        # ...
        raise NotImplementedError("NewsCollector.fetch() 待实现")

    def save_to_db(self, ticker: str, articles: list[dict[str, Any]]) -> int:
        """批量写入新闻数据，返回新增条数，TODO 实现"""
        raise NotImplementedError("save_to_db() 待实现")
