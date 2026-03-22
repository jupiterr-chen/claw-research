# tests/test_storage.py
"""
数据库模型与 Session 测试（使用 SQLite in-memory）。

运行：
    pytest tests/test_storage.py -v
"""
from __future__ import annotations

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.storage.models import Base, Company, FinancialStatement, CompanyInfo


@pytest.fixture(scope="module")
def db_session():
    """提供 in-memory SQLite session，每个测试模块共用一个。"""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


class TestCompanyModel:
    def test_insert_and_query(self, db_session):
        company = Company(
            ticker="NVDA",
            name="NVIDIA Corporation",
            exchange="NASDAQ",
            sector="ai_chips",
            value_chain_position="chip_designer",
            priority=1,
            is_hk=False,
        )
        db_session.add(company)
        db_session.commit()

        result = db_session.query(Company).filter_by(ticker="NVDA").first()
        assert result is not None
        assert result.name == "NVIDIA Corporation"
        assert result.is_hk is False

    def test_ticker_unique_constraint(self, db_session):
        from sqlalchemy.exc import IntegrityError
        dup = Company(
            ticker="NVDA",  # 重复
            name="Duplicate",
            exchange="NASDAQ",
            sector="ai_chips",
            value_chain_position="chip_designer",
        )
        db_session.add(dup)
        with pytest.raises(IntegrityError):
            db_session.commit()
        db_session.rollback()


class TestFinancialStatementModel:
    def test_insert_income_statement(self, db_session):
        stmt = FinancialStatement(
            ticker="NVDA",
            statement_type="income_statement",
            period_end="2024-01-28",
            revenue=60922000000.0,
            gross_profit=44301000000.0,
            r_and_d_expense=8675000000.0,
            net_income=29760000000.0,
        )
        db_session.add(stmt)
        db_session.commit()

        result = db_session.query(FinancialStatement).filter_by(
            ticker="NVDA", period_end="2024-01-28"
        ).first()
        assert result is not None
        assert result.revenue == 60922000000.0

    def test_r_and_d_pct_calculation(self, db_session):
        """验证研发支出占比可以从原始字段计算出来。"""
        result = db_session.query(FinancialStatement).filter_by(
            ticker="NVDA", period_end="2024-01-28"
        ).first()
        if result and result.revenue and result.r_and_d_expense:
            r_and_d_pct = result.r_and_d_expense / result.revenue
            assert 0.10 < r_and_d_pct < 0.20  # NVDA 研发占比约 14%
