# src/storage/database.py
"""
数据库引擎与 Session 管理。

使用方式：
    from src.storage.database import get_session, init_db

    # 初始化（建表）
    init_db()

    # 使用 Session（上下文管理器，自动提交/回滚）
    with get_session() as session:
        session.add(some_record)
        # 退出时自动 commit；异常时自动 rollback
"""
from __future__ import annotations

from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from src.utils.config import settings
from src.utils.logger import logger
from src.storage.models import Base


def _build_engine():
    """根据配置创建 SQLAlchemy engine。"""
    url = settings.database_url

    if settings.db_type == "sqlite":
        engine = create_engine(
            url,
            connect_args={"check_same_thread": False},
            echo=False,
        )
        # SQLite 性能优化：开启 WAL 模式
        @event.listens_for(engine, "connect")
        def set_sqlite_pragma(dbapi_conn, _):
            cursor = dbapi_conn.cursor()
            cursor.execute("PRAGMA journal_mode=WAL")
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()
    else:
        engine = create_engine(
            url,
            pool_size=5,
            max_overflow=10,
            pool_pre_ping=True,
            echo=False,
        )

    logger.info("数据库引擎初始化完成，类型: {}", settings.db_type)
    return engine


_engine = None
_SessionFactory = None


def get_engine():
    """获取（或初始化）数据库引擎（懒加载单例）。"""
    global _engine
    if _engine is None:
        _engine = _build_engine()
    return _engine


def init_db() -> None:
    """创建所有表（如果不存在）。"""
    engine = get_engine()
    Base.metadata.create_all(engine)
    logger.info("数据库表结构初始化完成")


def get_session_factory() -> sessionmaker:
    global _SessionFactory
    if _SessionFactory is None:
        _SessionFactory = sessionmaker(bind=get_engine(), expire_on_commit=False)
    return _SessionFactory


@contextmanager
def get_session() -> Generator[Session, None, None]:
    """
    提供数据库 Session 的上下文管理器。

    自动处理 commit / rollback / close。
    """
    factory = get_session_factory()
    session: Session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
