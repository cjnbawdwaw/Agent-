from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

import json

from langchain_community.vectorstores import FAISS

from .schemas import WeakPoint


class LongTermMemoryStore:
    """长时记忆：MySQL 负责结构化元数据，FAISS 负责相似度检索。"""

    def __init__(self, db_conn: Optional[Any], vector_store: FAISS) -> None:
        self.db_conn = db_conn
        self.vs = vector_store
        self._fallback_weak_points: List[WeakPoint] = []

    def upsert_weak_point(
        self,
        user_id: str,
        topic: str,
        related_tags: Optional[List[str]] = None,
        severity: int = 1,
        ttl_days: int = 30,
        explanation: Optional[str] = None,
        correct_answer: Optional[str] = None,
    ) -> None:
        expire_at = datetime.now(timezone.utc) + timedelta(days=ttl_days)
        related_tags = related_tags or []
        if self.db_conn is None:
            self._fallback_weak_points.append(
                WeakPoint(
                    user_id=user_id,
                    topic=topic,
                    related_tags=related_tags,
                    severity=severity,
                    hit_count=1,
                    created_at=datetime.now(timezone.utc),
                    expire_at=expire_at,
                )
            )
        else:
            with self.db_conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO weak_points (user_id, topic, related_tags, severity, hit_count, expire_at)
                    VALUES (%s, %s, %s, %s, 1, %s)
                    ON DUPLICATE KEY UPDATE
                      hit_count = hit_count + 1,
                      severity  = GREATEST(severity, VALUES(severity)),
                      expire_at = VALUES(expire_at);
                    """,
                    (user_id, topic, json.dumps(related_tags), severity, expire_at),
                )
        # 写入向量库：将“错误回答解释 + 正确答案”合成一段可检索文本
        text_chunks = [f"User {user_id} weak on {topic}.", explanation or "", correct_answer or ""]
        self.vs.add_texts(["\n".join(text_chunks)], metadatas=[{"user_id": user_id, "topic": topic}])

    def query_weak_points(self, user_id: str, role: str = "", topics: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        topics = topics or []
        if self.db_conn is None:
            rows = [
                wp
                for wp in self._fallback_weak_points
                if wp.user_id == user_id and (wp.expire_at is None or wp.expire_at > datetime.now(timezone.utc))
            ]
            if topics:
                rows = [wp for wp in rows if wp.topic in topics]
            rows = sorted(rows, key=lambda x: (x.severity, x.hit_count), reverse=True)[:20]
            return [wp.__dict__ for wp in rows]

        with self.db_conn.cursor() as cur:
            if topics:
                placeholders = ",".join(["%s"] * len(topics))
                sql = f"""
                    SELECT user_id, topic, related_tags, severity, hit_count, created_at, expire_at
                    FROM weak_points
                    WHERE user_id = %s
                      AND topic IN ({placeholders})
                      AND (expire_at IS NULL OR expire_at > NOW())
                    ORDER BY severity DESC, hit_count DESC
                    LIMIT 20;
                """
                cur.execute(sql, [user_id, *topics])
            else:
                cur.execute(
                    """
                    SELECT user_id, topic, related_tags, severity, hit_count, created_at, expire_at
                    FROM weak_points
                    WHERE user_id = %s AND (expire_at IS NULL OR expire_at > NOW())
                    ORDER BY severity DESC, hit_count DESC
                    LIMIT 20;
                    """,
                    (user_id,),
                )
            rows = cur.fetchall()
        return [
            WeakPoint(
                user_id=row[0],
                topic=row[1],
                related_tags=json.loads(row[2]) if row[2] else [],
                severity=row[3],
                hit_count=row[4],
                created_at=row[5],
                expire_at=row[6],
            ).__dict__
            for row in rows
        ]

    def expire_weak_points(self) -> None:
        if self.db_conn is None:
            now = datetime.now(timezone.utc)
            self._fallback_weak_points = [wp for wp in self._fallback_weak_points if wp.expire_at is None or wp.expire_at > now]
            return
        with self.db_conn.cursor() as cur:
            cur.execute("DELETE FROM weak_points WHERE expire_at IS NOT NULL AND expire_at < NOW();")

