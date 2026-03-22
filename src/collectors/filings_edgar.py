# src/collectors/filings_edgar.py
"""
SEC EDGAR 监管文件采集器（美股）。

采集内容：
- 10-K（年度报告）
- 10-Q（季度报告）
- 8-K（重大事项公告）

文件下载到本地：data/raw/filings/{ticker}/{filing_type}/

参考：
- https://www.sec.gov/developer
- sec-edgar-downloader 文档

TODO（第一阶段实现）：
  [ ] 实现 fetch() 调用 sec-edgar-downloader 下载文件
  [ ] 解析文件元数据（日期、accession number）写入 Filing 表
  [ ] 跳过已下载的文件（根据 Filing 表判断）
  [ ] 添加测试 tests/test_filings_edgar.py
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from src.collectors.base import BaseCollector, CollectorError
from src.utils.config import settings
from src.utils.logger import logger

# 文件存储根目录
FILINGS_ROOT = Path("data/raw/filings")


class EdgarFilingsCollector(BaseCollector):
    """
    SEC EDGAR 监管文件下载器。

    使用示例：
        collector = EdgarFilingsCollector()
        result = collector.fetch("NVDA", filing_type="10-K", max_filings=3)
        # result = {
        #   "ticker": "NVDA",
        #   "filing_type": "10-K",
        #   "downloaded": ["data/raw/filings/NVDA/10-K/2024-01-26/..."],
        #   "count": 3,
        # }
    """

    name = "edgar"
    delay = 0.5    # EDGAR 官方限制不严，但保持礼貌间隔

    # SEC 要求 User-Agent 包含联系信息
    USER_AGENT = "ResearchProject research@example.com"

    def fetch(
        self,
        ticker: str,
        filing_type: str = "10-K",
        max_filings: int = 3,
        **kwargs,
    ) -> dict[str, Any]:
        """
        下载指定公司的 SEC 监管文件。

        Args:
            ticker: 美股代码，如 "NVDA"
            filing_type: 文件类型，"10-K"/"10-Q"/"8-K"
            max_filings: 最多下载几份

        Returns:
            包含下载路径列表和数量的字典

        Raises:
            CollectorError: 下载失败或 CIK 查找不到时
        """
        # TODO: 实现下载逻辑
        # from sec_edgar_downloader import Downloader
        # dl = Downloader("ResearchProject", "research@example.com", FILINGS_ROOT)
        # dl.get(filing_type, ticker, limit=max_filings)
        # ...
        raise NotImplementedError("EdgarFilingsCollector.fetch() 待实现")

    def save_metadata_to_db(self, ticker: str, filing_type: str, file_paths: list[str]) -> None:
        """将文件元数据写入 Filing 表，TODO 实现"""
        raise NotImplementedError("save_metadata_to_db() 待实现")
