from typing import Any, Dict, Optional

from urllib.parse import urlparse

import pymysql


def init_db(settings: Dict[str, Any], allow_fallback: bool = True) -> Optional[pymysql.connections.Connection]:
    """初始化 MySQL 连接并确保基础表存在。

    这里改成 MySQL 版本，保持表结构与你已经创建的一致，便于直接复用。
    """
    dsn = settings.get("database", {}).get("dsn")
    if not dsn:
        raise ValueError("Database DSN is required in config.database.dsn")

    parsed = urlparse(dsn)
    try:
        conn = pymysql.connect(
            host=parsed.hostname or "localhost",
            port=parsed.port or 3306,
            user=parsed.username or "root",
            password=parsed.password or "",
            database=(parsed.path or "/interview_coach").lstrip("/"),
            charset="utf8mb4",
            autocommit=True,
        )
    except Exception:
        if not allow_fallback:
            raise
        return None

    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
              id        VARCHAR(64) PRIMARY KEY,
              created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS interview_sessions (
              id         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
              user_id    VARCHAR(64) NOT NULL,
              role       VARCHAR(64) NOT NULL,
              summary    TEXT,
              created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
              INDEX idx_interview_user (user_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS weak_points (
              id           BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
              user_id      VARCHAR(64) NOT NULL,
              topic        VARCHAR(128) NOT NULL,
              related_tags JSON NULL,
              severity     INT NOT NULL DEFAULT 1,
              hit_count    INT NOT NULL DEFAULT 1,
              created_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
              expire_at    DATETIME NULL,
              CONSTRAINT uq_weak_points_user_topic UNIQUE (user_id, topic),
              INDEX idx_weak_user (user_id),
              INDEX idx_weak_expire (expire_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        )
    return conn