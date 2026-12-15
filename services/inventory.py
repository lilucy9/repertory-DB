"""库存业务服务。

所有会改变库存数量的操作都必须经过本文件中的 stock_in / stock_out / stocktake，
它们在同一事务内完成“校验 + 修改库存 + 写流水”。其他模块不要直接 UPDATE
material.current_qty。
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from database import get_connection

STATUS_NORMAL = "正常"
STATUS_LOW = "需订货"
STATUS_HIGH = "库存过高"


def _to_date(value: date | str, field_name: str) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value))
    except ValueError as exc:
        raise ValueError(f"{field_name}格式应为 YYYY-MM-DD") from exc


def _check_material_numbers(max_qty: int, min_qty: int) -> None:
    if max_qty < 0 or min_qty < 0:
        raise ValueError("最大库存和最小库存不能小于 0")
    if max_qty < min_qty:
        raise ValueError("最大库存不能小于最小库存")


def list_materials(keyword: str = "", supplier: str = "") -> list[dict[str, Any]]:
    """物料列表，支持按编号/名称/规格和供货单位模糊筛选。"""
    keyword = (keyword or "").strip()
    supplier = (supplier or "").strip()
    sql = """
        SELECT
            id, code, name, spec, unit, supplier,
            max_qty, min_qty, current_qty,
            CASE
                WHEN current_qty <= min_qty THEN %s
                WHEN current_qty >= max_qty THEN %s
                ELSE %s
            END AS stock_status
        FROM material
        WHERE (code LIKE %s OR name LIKE %s OR spec LIKE %s)
          AND supplier LIKE %s
        ORDER BY code
    """
    params = (
        STATUS_LOW, STATUS_HIGH, STATUS_NORMAL,
        f"%{keyword}%", f"%{keyword}%", f"%{keyword}%", f"%{supplier}%",
    )
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            return list(cursor.fetchall())


def get_material(material_id: int) -> dict[str, Any] | None:
    sql = """
        SELECT id, code, name, spec, unit, supplier, max_qty, min_qty, current_qty
        FROM material
        WHERE id = %s
    """
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, (material_id,))
            return cursor.fetchone()


def create_material(
    code: str,
    name: str,
    spec: str = "",
    unit: str = "个",
    supplier: str = "",
    max_qty: int = 0,
    min_qty: int = 0,
    current_qty: int = 0,
) -> int:
    """新建物料。期初库存只能用于初始化，之后必须通过入库/出库/盘点变更。"""
    code = (code or "").strip()
    name = (name or "").strip()
    if not code or not name:
        raise ValueError("物料编号和名称不能为空")
    _check_material_numbers(int(max_qty), int(min_qty))
    if current_qty < 0:
        raise ValueError("期初库存不能小于 0")
    if current_qty > max_qty:
        raise ValueError("期初库存不能超过最大库存")

    sql = """
        INSERT INTO material
            (code, name, spec, unit, supplier, max_qty, min_qty, current_qty)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    params = (
        code, name, (spec or "").strip(), (unit or "个").strip(),
        (supplier or "").strip(), int(max_qty), int(min_qty), int(current_qty),
    )
    with get_connection() as conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, params)
                material_id = cursor.lastrowid
            conn.commit()
            return material_id
        except Exception:
            conn.rollback()
            raise


def update_material(
    material_id: int,
    code: str,
    name: str,
    spec: str = "",
    unit: str = "个",
    supplier: str = "",
    max_qty: int = 0,
    min_qty: int = 0,
) -> None:
    """修改物料资料，不直接修改 current_qty。"""
    code = (code or "").strip()
    name = (name or "").strip()
    if not code or not name:
        raise ValueError("物料编号和名称不能为空")
    _check_material_numbers(int(max_qty), int(min_qty))

    sql = """
        UPDATE material
        SET code = %s,
            name = %s,
            spec = %s,
            unit = %s,
            supplier = %s,
            max_qty = %s,
            min_qty = %s,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = %s
    """
    params = (
        code, name, (spec or "").strip(), (unit or "个").strip(),
        (supplier or "").strip(), int(max_qty), int(min_qty), material_id,
    )
    with get_connection() as conn:
        try:
            with conn.cursor() as cursor:
                affected = cursor.execute(sql, params)
                if affected == 0:
                    raise ValueError("物料不存在")
            conn.commit()
        except Exception:
            conn.rollback()
            raise


def _lock_material(cursor, material_id: int) -> dict[str, Any]:
    cursor.execute(
        "SELECT id, code, name, current_qty, min_qty, max_qty "
        "FROM material WHERE id = %s FOR UPDATE",
        (material_id,),
    )
    material = cursor.fetchone()
    if not material:
        raise ValueError("物料不存在")
    return material


def stock_in(
    material_id: int,
    qty: int,
    in_date: date | str,
    operator: str = "",
    remark: str = "",
) -> None:
    """采购入库：库存增加，且不能超过最大库存。"""
    qty = int(qty)
    if qty <= 0:
        raise ValueError("入库数量必须大于 0")
    in_date = _to_date(in_date, "入库日期")

    with get_connection() as conn:
        try:
            with conn.cursor() as cursor:
                material = _lock_material(cursor, material_id)
                if material["current_qty"] + qty > material["max_qty"]:
                    raise ValueError(
                        f"入库后库存将超过最大库存（当前 {material['current_qty']}，"
                        f"最大 {material['max_qty']}，本次入库 {qty}）"
                    )
                cursor.execute(
                    "UPDATE material SET current_qty = current_qty + %s, "
                    "updated_at = CURRENT_TIMESTAMP WHERE id = %s",
                    (qty, material_id),
                )
                cursor.execute(
                    """
                    INSERT INTO inbound_record
                        (material_id, qty, in_date, operator, remark)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (material_id, qty, in_date, (operator or "")[:50], (remark or "")[:255]),
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise


def stock_out(
    material_id: int,
    qty: int,
    out_date: date | str,
    operator: str = "",
    remark: str = "",
) -> None:
    """生产领料/销售提货：库存减少，且不能扣成负数。"""
    qty = int(qty)
    if qty <= 0:
        raise ValueError("出库数量必须大于 0")
    out_date = _to_date(out_date, "出库日期")

    with get_connection() as conn:
        try:
            with conn.cursor() as cursor:
                material = _lock_material(cursor, material_id)
                if material["current_qty"] < qty:
                    raise ValueError(
                        f"库存不足（当前 {material['current_qty']}，本次出库 {qty}）"
                    )
                cursor.execute(
                    "UPDATE material SET current_qty = current_qty - %s, "
                    "updated_at = CURRENT_TIMESTAMP WHERE id = %s",
                    (qty, material_id),
                )
                cursor.execute(
                    """
                    INSERT INTO outbound_record
                        (material_id, qty, out_date, operator, remark)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (material_id, qty, out_date, (operator or "")[:50], (remark or "")[:255]),
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise


def stocktake(
    material_id: int,
    actual_qty: int,
    check_date: date | str,
    operator: str = "",
    remark: str = "",
) -> int:
    """盘点：把库存调整为实盘数量，并记录盘盈/盘亏差异。返回差异值。"""
    actual_qty = int(actual_qty)
    if actual_qty < 0:
        raise ValueError("实盘数量不能小于 0")
    check_date = _to_date(check_date, "盘点日期")

    with get_connection() as conn:
        try:
            with conn.cursor() as cursor:
                material = _lock_material(cursor, material_id)
                diff_qty = actual_qty - material["current_qty"]
                cursor.execute(
                    "UPDATE material SET current_qty = %s, "
                    "updated_at = CURRENT_TIMESTAMP WHERE id = %s",
                    (actual_qty, material_id),
                )
                cursor.execute(
                    """
                    INSERT INTO stocktake_record
                        (material_id, actual_qty, diff_qty, check_date, operator, remark)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (
                        material_id, actual_qty, diff_qty, check_date,
                        (operator or "")[:50], (remark or "")[:255],
                    ),
                )
            conn.commit()
            return diff_qty
        except Exception:
            conn.rollback()
            raise


def list_inbound(
    material_id: int | None = None,
    start_date: date | str | None = None,
    end_date: date | str | None = None,
) -> list[dict[str, Any]]:
    where = []
    params: list[Any] = []
    if material_id:
        where.append("r.material_id = %s")
        params.append(material_id)
    if start_date:
        where.append("r.in_date >= %s")
        params.append(_to_date(start_date, "开始日期"))
    if end_date:
        where.append("r.in_date <= %s")
        params.append(_to_date(end_date, "结束日期"))
    sql = """
        SELECT r.id, r.material_id, m.code, m.name, r.qty, r.in_date,
               r.operator, r.remark
        FROM inbound_record r
        JOIN material m ON m.id = r.material_id
    """
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY r.in_date DESC, r.id DESC"
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            return list(cursor.fetchall())


def list_outbound(
    material_id: int | None = None,
    start_date: date | str | None = None,
    end_date: date | str | None = None,
) -> list[dict[str, Any]]:
    where = []
    params: list[Any] = []
    if material_id:
        where.append("r.material_id = %s")
        params.append(material_id)
    if start_date:
        where.append("r.out_date >= %s")
        params.append(_to_date(start_date, "开始日期"))
    if end_date:
        where.append("r.out_date <= %s")
        params.append(_to_date(end_date, "结束日期"))
    sql = """
        SELECT r.id, r.material_id, m.code, m.name, r.qty, r.out_date,
               r.operator, r.remark
        FROM outbound_record r
        JOIN material m ON m.id = r.material_id
    """
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY r.out_date DESC, r.id DESC"
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            return list(cursor.fetchall())


def list_stocktakes(
    material_id: int | None = None,
    start_date: date | str | None = None,
    end_date: date | str | None = None,
) -> list[dict[str, Any]]:
    where = []
    params: list[Any] = []
    if material_id:
        where.append("r.material_id = %s")
        params.append(material_id)
    if start_date:
        where.append("r.check_date >= %s")
        params.append(_to_date(start_date, "开始日期"))
    if end_date:
        where.append("r.check_date <= %s")
        params.append(_to_date(end_date, "结束日期"))
    sql = """
        SELECT r.id, r.material_id, m.code, m.name, r.actual_qty, r.diff_qty,
               r.check_date, r.operator, r.remark
        FROM stocktake_record r
        JOIN material m ON m.id = r.material_id
    """
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY r.check_date DESC, r.id DESC"
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            return list(cursor.fetchall())


def monthly_report(
    year_month: str,
    keyword: str = "",
    supplier: str = "",
) -> list[dict[str, Any]]:
    """月度报表：本月入库、出库、盘点调整、期初与期末库存。"""
    year_month = (year_month or "").strip()
    try:
        datetime.strptime(year_month, "%Y-%m")
    except ValueError as exc:
        raise ValueError("月份格式应为 YYYY-MM") from exc

    sql = """
        SELECT
            m.id, m.code, m.name, m.spec, m.unit, m.supplier,
            m.max_qty, m.min_qty,
            COALESCE(i.qty_in, 0) AS qty_in,
            COALESCE(o.qty_out, 0) AS qty_out,
            COALESCE(s.adjust_qty, 0) AS adjust_qty,
            (m.current_qty - COALESCE(i.qty_in, 0) + COALESCE(o.qty_out, 0)
                - COALESCE(s.adjust_qty, 0)) AS opening_qty,
            m.current_qty AS closing_qty,
            CASE
                WHEN m.current_qty <= m.min_qty THEN %s
                WHEN m.current_qty >= m.max_qty THEN %s
                ELSE %s
            END AS stock_status
        FROM material m
        LEFT JOIN (
            SELECT material_id, SUM(qty) AS qty_in
            FROM inbound_record
            WHERE DATE_FORMAT(in_date, '%%Y-%%m') = %s
            GROUP BY material_id
        ) i ON i.material_id = m.id
        LEFT JOIN (
            SELECT material_id, SUM(qty) AS qty_out
            FROM outbound_record
            WHERE DATE_FORMAT(out_date, '%%Y-%%m') = %s
            GROUP BY material_id
        ) o ON o.material_id = m.id
        LEFT JOIN (
            SELECT material_id, SUM(diff_qty) AS adjust_qty
            FROM stocktake_record
            WHERE DATE_FORMAT(check_date, '%%Y-%%m') = %s
            GROUP BY material_id
        ) s ON s.material_id = m.id
        WHERE (m.code LIKE %s OR m.name LIKE %s OR m.spec LIKE %s)
          AND m.supplier LIKE %s
        ORDER BY m.code
    """
    params = (
        STATUS_LOW, STATUS_HIGH, STATUS_NORMAL,
        year_month, year_month, year_month,
        f"%{keyword.strip()}%", f"%{keyword.strip()}%",
        f"%{keyword.strip()}%", f"%{(supplier or '').strip()}%",
    )
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            return list(cursor.fetchall())
