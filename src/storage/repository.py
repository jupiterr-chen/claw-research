# src/storage/repository.py
"""
数据仓库层（Repository Pattern）。

封装所有数据库读写操作，采集器调用这里的函数入库，
上层分析代码调用这里的函数查询，不直接操作 Session。

设计原则：
- 写入全部使用 upsert（有则更新 fetched_at，无则插入）
- 查询函数返回 Python 原生类型（dict/list），不暴露 ORM 对象给上层
- 每个函数职责单一，保持可测试性
"""
from __future__ import annotations

from datetime import datetime, date
from typing import Any

from sqlalchemy import select, update
from sqlalchemy.dialects.sqlite import insert as sqlite_insert

from src.storage.database import get_session
from src.storage.models import (
    Company, FinancialStatement, CompanyInfo,
    PriceHistory, Filing, NewsArticle,
)
from src.utils.logger import logger


# ── 公司清单 ─────────────────────────────────────────────────────

def upsert_company(data: dict[str, Any]) -> None:
    """
    同步公司基本信息（来自 config/companies.yaml）。
    ticker 已存在则更新，不存在则插入。
    """
    # TODO: 实现 upsert 逻辑
    # with get_session() as session:
    #     existing = session.scalar(select(Company).where(Company.ticker == data["ticker"]))
    #     if existing:
    #         for k, v in data.items():
    #             setattr(existing, k, v)
    #     else:
    #         session.add(Company(**data))
    raise NotImplementedError("upsert_company() 待实现")


def get_all_tickers(priority: int | None = None) -> list[str]:
    """
    从数据库获取目标公司 ticker 列表。

    Args:
        priority: 若指定，只返回该优先级的 ticker；None 表示全部

    Returns:
        ticker 字符串列表，如 ["NVDA", "GOOGL", "00700.HK"]
    """
    # TODO: 实现查询逻辑
    raise NotImplementedError("get_all_tickers() 待实现")


# ── 财务报表 ─────────────────────────────────────────────────────

def upsert_financial_statement(ticker: str, records: list[dict[str, Any]]) -> int:
    """
    批量写入财务报表数据，返回新增/更新条数。

    Args:
        ticker: 股票代码
        records: 财务数据列表，每条对应一个报告期

    Returns:
        成功写入的条数
    """
    # TODO: 实现 upsert 逻辑
    # 注意：period_end + ticker + statement_type 三字段联合唯一
    raise NotImplementedError("upsert_financial_statement() 待实现")


def upsert_company_info(ticker: str, info: dict[str, Any]) -> None:
    """写入公司快照数据（市值、倍数等），按 ticker + 日期去重。"""
    # TODO: 实现
    raise NotImplementedError("upsert_company_info() 待实现")


def upsert_price_history(ticker: str, rows: list[dict[str, Any]]) -> int:
    """
    批量写入日K行情，返回新增条数。

    Args:
        rows: 每条包含 date/open/high/low/close/volume/adj_close
    """
    # TODO: 实现
    raise NotImplementedError("upsert_price_history() 待实现")


def get_financial_statements(
    ticker: str,
    statement_type: str,
    limit: int = 20,
) -> list[dict[str, Any]]:
    """
    查询某只股票的财务报表历史，按报告期降序。

    Args:
        ticker: 股票代码
        statement_type: "income_statement" | "balance_sheet" | "cash_flow"
        limit: 最多返回条数

    Returns:
        dict 列表，每条对应一个报告期
    """
    # TODO: 实现查询逻辑
    raise NotImplementedError("get_financial_statements() 待实现")


# ── 监管文件 ─────────────────────────────────────────────────────

def upsert_filing(ticker: str, filing_data: dict[str, Any]) -> bool:
    """
    写入监管文件元数据。

    Returns:
        True 表示新插入，False 表示已存在（跳过下载）
    """
    # TODO: 实现
    raise NotImplementedError("upsert_filing() 待实现")


def filing_exists(ticker: str, filing_type: str, filing_date: str) -> bool:
    """检查某份文件是否已下载入库，用于断点续传。"""
    # TODO: 实现
    raise NotImplementedError("filing_exists() 待实现")


# ── 新闻舆情 ─────────────────────────────────────────────────────

def bulk_insert_news(ticker: str, articles: list[dict[str, Any]]) -> int:
    """
    批量插入新闻（已存在的 URL 跳过）。

    Returns:
        实际新增的条数
    """
    # TODO: 实现（基于 url 去重）
    raise NotImplementedError("bulk_insert_news() 待实现")


def get_latest_news(ticker: str, limit: int = 20) -> list[dict[str, Any]]:
    """查询最新新闻，按发布时间降序。"""
    # TODO: 实现
    raise NotImplementedError("get_latest_news() 待实现")
