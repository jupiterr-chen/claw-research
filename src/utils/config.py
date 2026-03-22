# src/utils/config.py
"""
配置加载模块。

通过 pydantic-settings 统一管理环境变量和配置文件。
使用方式：
    from src.utils.config import settings
    print(settings.db_type)
"""
from __future__ import annotations

from pathlib import Path
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


_ENV_FILE = Path(__file__).parent.parent.parent / "config" / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # 数据库
    db_type: str = "sqlite"
    db_path: str = "data/research.db"
    pg_host: str = "localhost"
    pg_port: int = 5432
    pg_user: str = "research"
    pg_password: str = ""
    pg_database: str = "research"

    # API Keys
    news_api_key: str = ""
    futu_app_id: str = ""
    futu_app_secret: str = ""

    # 采集行为
    fetch_delay_seconds: float = 1.5
    cache_ttl_financials: int = 86400
    cache_ttl_filings: int = 604800
    cache_ttl_news: int = 3600

    # 日志
    log_level: str = "INFO"
    log_file: str = "logs/research.log"

    @field_validator("db_type")
    @classmethod
    def validate_db_type(cls, v: str) -> str:
        allowed = {"sqlite", "postgresql"}
        if v not in allowed:
            raise ValueError(f"db_type 必须是 {allowed} 之一，收到: {v}")
        return v

    @property
    def database_url(self) -> str:
        """返回 SQLAlchemy 连接字符串。"""
        if self.db_type == "sqlite":
            return f"sqlite:///{self.db_path}"
        return (
            f"postgresql+psycopg2://{self.pg_user}:{self.pg_password}"
            f"@{self.pg_host}:{self.pg_port}/{self.pg_database}"
        )


# 单例，全局共享
settings = Settings()
