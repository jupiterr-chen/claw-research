# scripts/init_db.py
"""
数据库初始化脚本。

功能：
1. 创建所有数据库表（如果不存在）
2. 从 config/companies.yaml 同步目标公司到 companies 表

运行：
    python scripts/init_db.py
"""
from __future__ import annotations

import sys
from pathlib import Path

# 确保项目根目录在 sys.path 中
sys.path.insert(0, str(Path(__file__).parent.parent))

import yaml

from src.storage.database import init_db, get_session
from src.storage.models import Company
from src.utils.config import settings
from src.utils.logger import logger, setup_logger


def sync_companies(companies_yaml: Path) -> None:
    """将 companies.yaml 中的公司列表同步到数据库。"""
    with open(companies_yaml, encoding="utf-8") as f:
        config = yaml.safe_load(f)

    all_companies: list[dict] = []

    for item in config.get("us_stocks", []):
        item["is_hk"] = False
        all_companies.append(item)

    for item in config.get("hk_stocks", []):
        item["is_hk"] = True
        all_companies.append(item)

    with get_session() as session:
        for item in all_companies:
            existing = session.query(Company).filter_by(ticker=item["ticker"]).first()
            if existing:
                # 更新字段
                for k, v in item.items():
                    if hasattr(existing, k):
                        setattr(existing, k, v)
                logger.debug("更新公司: {}", item["ticker"])
            else:
                company = Company(
                    ticker=item["ticker"],
                    name=item["name"],
                    name_en=item.get("name_en"),
                    exchange=item["exchange"],
                    sector=item["sector"],
                    value_chain_position=item["value_chain_position"],
                    priority=item.get("priority", 1),
                    is_hk=item["is_hk"],
                )
                session.add(company)
                logger.info("新增公司: {} ({})", item["ticker"], item["name"])

    logger.info("公司同步完成，共 {} 条", len(all_companies))


def main():
    setup_logger(settings.log_level)
    logger.info("开始初始化数据库...")
    logger.info("数据库连接: {}", settings.database_url)

    # 1. 创建表结构
    init_db()

    # 2. 同步公司列表
    companies_yaml = Path(__file__).parent.parent / "config" / "companies.yaml"
    if companies_yaml.exists():
        sync_companies(companies_yaml)
    else:
        logger.warning("未找到 config/companies.yaml，跳过公司同步")

    logger.info("初始化完成 ✓")


if __name__ == "__main__":
    main()
