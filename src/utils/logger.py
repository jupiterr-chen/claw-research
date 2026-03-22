# src/utils/logger.py
"""
统一日志配置（基于 loguru）。

使用方式：
    from src.utils.logger import logger
    logger.info("开始采集 NVDA 财务数据")
    logger.warning("yfinance 返回空数据，ticker={}", ticker)
"""
from __future__ import annotations

import sys
from pathlib import Path
from loguru import logger


def setup_logger(log_level: str = "INFO", log_file: str | None = None) -> None:
    """初始化日志配置，应在程序入口处调用一次。"""
    logger.remove()

    # 控制台输出（带颜色）
    logger.add(
        sys.stdout,
        level=log_level,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
            "<level>{message}</level>"
        ),
        colorize=True,
    )

    # 文件输出（轮转，保留 30 天）
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        logger.add(
            log_file,
            level=log_level,
            rotation="1 day",
            retention="30 days",
            encoding="utf-8",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
        )


# 直接导出，调用方 `from src.utils.logger import logger` 即可使用
__all__ = ["logger", "setup_logger"]
