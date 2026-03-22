# src/storage/models.py
"""
SQLAlchemy ORM 数据模型（第一、二层数据库 schema）。

表结构设计原则：
- raw_* 表：存储采集的原始数据，不做转换，保留 JSON 备查
- 每条记录带 fetched_at 时间戳，支持历史版本追溯
- ticker + period/date 联合唯一约束，防止重复写入
"""
from __future__ import annotations

from datetime import datetime
from sqlalchemy import (
    String, Float, Integer, DateTime, Text, JSON,
    UniqueConstraint, Index,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


# ── 公司基本信息 ─────────────────────────────────────────────────

class Company(Base):
    """目标公司清单（从 config/companies.yaml 同步）。"""
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ticker: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    name_en: Mapped[str | None] = mapped_column(String(100))
    exchange: Mapped[str] = mapped_column(String(20), nullable=False)
    sector: Mapped[str] = mapped_column(String(50), nullable=False)
    value_chain_position: Mapped[str] = mapped_column(String(50), nullable=False)
    priority: Mapped[int] = mapped_column(Integer, default=1)
    is_hk: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )


# ── 财务数据 ─────────────────────────────────────────────────────

class FinancialStatement(Base):
    """
    损益表 / 资产负债表 / 现金流量表关键指标。

    只存储分析中会用到的核心字段，完整原始 JSON 存 raw_json 备查。
    """
    __tablename__ = "financial_statements"
    __table_args__ = (
        UniqueConstraint("ticker", "statement_type", "period_end", name="uq_stmt"),
        Index("ix_stmt_ticker", "ticker"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ticker: Mapped[str] = mapped_column(String(20), nullable=False)
    statement_type: Mapped[str] = mapped_column(String(20), nullable=False)
    # income_statement | balance_sheet | cash_flow
    period_end: Mapped[str] = mapped_column(String(10), nullable=False)
    # YYYY-MM-DD

    # 损益表核心字段（单位：美元 / 港元）
    revenue: Mapped[float | None] = mapped_column(Float)
    gross_profit: Mapped[float | None] = mapped_column(Float)
    operating_income: Mapped[float | None] = mapped_column(Float)
    net_income: Mapped[float | None] = mapped_column(Float)
    r_and_d_expense: Mapped[float | None] = mapped_column(Float)
    ebitda: Mapped[float | None] = mapped_column(Float)

    # 资产负债表核心字段
    total_assets: Mapped[float | None] = mapped_column(Float)
    total_debt: Mapped[float | None] = mapped_column(Float)
    cash_and_equivalents: Mapped[float | None] = mapped_column(Float)
    stockholders_equity: Mapped[float | None] = mapped_column(Float)

    # 现金流量表核心字段
    operating_cash_flow: Mapped[float | None] = mapped_column(Float)
    capex: Mapped[float | None] = mapped_column(Float)
    free_cash_flow: Mapped[float | None] = mapped_column(Float)

    # 原始数据备份
    raw_json: Mapped[dict | None] = mapped_column(JSON)
    fetched_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class CompanyInfo(Base):
    """公司行情与基本面快照（每次采集覆盖写入）。"""
    __tablename__ = "company_info"
    __table_args__ = (
        UniqueConstraint("ticker", "snapshot_date", name="uq_info_snapshot"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ticker: Mapped[str] = mapped_column(String(20), nullable=False)
    snapshot_date: Mapped[str] = mapped_column(String(10), nullable=False)

    market_cap: Mapped[float | None] = mapped_column(Float)
    enterprise_value: Mapped[float | None] = mapped_column(Float)
    pe_ratio: Mapped[float | None] = mapped_column(Float)
    ps_ratio: Mapped[float | None] = mapped_column(Float)
    pb_ratio: Mapped[float | None] = mapped_column(Float)
    ev_to_ebitda: Mapped[float | None] = mapped_column(Float)
    ev_to_revenue: Mapped[float | None] = mapped_column(Float)
    gross_margin: Mapped[float | None] = mapped_column(Float)
    operating_margin: Mapped[float | None] = mapped_column(Float)
    net_margin: Mapped[float | None] = mapped_column(Float)
    r_and_d_pct: Mapped[float | None] = mapped_column(Float)
    employee_count: Mapped[int | None] = mapped_column(Integer)

    raw_json: Mapped[dict | None] = mapped_column(JSON)
    fetched_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class PriceHistory(Base):
    """日K行情数据。"""
    __tablename__ = "price_history"
    __table_args__ = (
        UniqueConstraint("ticker", "date", name="uq_price"),
        Index("ix_price_ticker_date", "ticker", "date"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ticker: Mapped[str] = mapped_column(String(20), nullable=False)
    date: Mapped[str] = mapped_column(String(10), nullable=False)
    open: Mapped[float | None] = mapped_column(Float)
    high: Mapped[float | None] = mapped_column(Float)
    low: Mapped[float | None] = mapped_column(Float)
    close: Mapped[float | None] = mapped_column(Float)
    volume: Mapped[float | None] = mapped_column(Float)
    adj_close: Mapped[float | None] = mapped_column(Float)


# ── 监管文件 ─────────────────────────────────────────────────────

class Filing(Base):
    """SEC / 港交所监管文件元数据。"""
    __tablename__ = "filings"
    __table_args__ = (
        UniqueConstraint("ticker", "filing_type", "filing_date", name="uq_filing"),
        Index("ix_filing_ticker", "ticker"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ticker: Mapped[str] = mapped_column(String(20), nullable=False)
    filing_type: Mapped[str] = mapped_column(String(20), nullable=False)
    # 10-K | 10-Q | 8-K | annual_report | interim_report
    filing_date: Mapped[str] = mapped_column(String(10), nullable=False)
    period_of_report: Mapped[str | None] = mapped_column(String(10))
    local_path: Mapped[str | None] = mapped_column(String(500))
    # 本地文件路径，相对于项目根目录
    accession_number: Mapped[str | None] = mapped_column(String(50))
    # SEC accession number
    fetched_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


# ── 新闻舆情 ─────────────────────────────────────────────────────

class NewsArticle(Base):
    """新闻文章元数据（不存全文，只存摘要和链接）。"""
    __tablename__ = "news_articles"
    __table_args__ = (
        UniqueConstraint("ticker", "url", name="uq_news"),
        Index("ix_news_ticker_published", "ticker", "published_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ticker: Mapped[str] = mapped_column(String(20), nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    url: Mapped[str] = mapped_column(String(1000), nullable=False)
    source: Mapped[str | None] = mapped_column(String(100))
    published_at: Mapped[str | None] = mapped_column(String(30))
    sentiment_score: Mapped[float | None] = mapped_column(Float)
    # -1.0（负面）~ +1.0（正面），第二阶段 NLP 填充
    fetched_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
