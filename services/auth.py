"""登录认证服务。"""

from __future__ import annotations

from database import get_connection
from security import verify_password


def authenticate(username: str, password: str) -> dict | None:
    """校验用户名和密码，成功返回用户信息，失败返回 None。"""
    username = (username or "").strip()
    if not username or not password:
        return None

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, username, display_name, password_hash, role, is_active
                FROM users
                WHERE username = %s
                LIMIT 1
                """,
                (username,),
            )
            user = cursor.fetchone()

    if not user or not user["is_active"]:
        return None
    if not verify_password(password, user["password_hash"]):
        return None

    return {
        "id": user["id"],
        "username": user["username"],
        "display_name": user["display_name"],
        "role": user["role"],
    }
