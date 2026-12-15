"""MySQL 连接与基础执行函数。"""

from __future__ import annotations

from typing import Any, Iterable

import pymysql
from pymysql.cursors import DictCursor

from config import DB_CONFIG


def get_connection() -> pymysql.connections.Connection:
    """返回一个字典游标、手动提交的连接。"""
    return pymysql.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_CONFIG["database"],
        charset=DB_CONFIG["charset"],
        cursorclass=DictCursor,
        autocommit=False,
        connect_timeout=5,
    )


def fetch_all(sql: str, params: Iterable[Any] | None = None) -> list[dict[str, Any]]:
    """执行查询并返回所有行。"""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, params or ())
            return list(cursor.fetchall())


def fetch_one(sql: str, params: Iterable[Any] | None = None) -> dict[str, Any] | None:
    """执行查询并返回第一行，没有结果时返回 None。"""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, params or ())
            return cursor.fetchone()


def execute(sql: str, params: Iterable[Any] | None = None) -> int:
    """执行一条写 SQL，提交后返回影响行数。"""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute(sql, params or ())
        conn.commit()
        return affected
