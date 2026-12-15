-- 库存管理系统数据库结构
-- 运行方式（MySQL 客户端）：
--   SOURCE 数据库路径/sql/schema.sql;
-- 需要 MySQL 8.0.16+（使用 CHECK 约束）。

SET NAMES utf8mb4;

CREATE DATABASE IF NOT EXISTS inventory_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE inventory_db;

CREATE TABLE IF NOT EXISTS users (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    display_name VARCHAR(50) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'admin',
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uk_users_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS material (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    code VARCHAR(30) NOT NULL,
    name VARCHAR(100) NOT NULL,
    spec VARCHAR(100) NULL,
    unit VARCHAR(20) NOT NULL DEFAULT '个',
    supplier VARCHAR(100) NULL,
    max_qty INT NOT NULL,
    min_qty INT NOT NULL,
    current_qty INT NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uk_material_code (code),
    KEY idx_material_name (name),
    KEY idx_material_supplier (supplier),
    CONSTRAINT chk_material_max_qty CHECK (max_qty >= 0),
    CONSTRAINT chk_material_min_qty CHECK (min_qty >= 0),
    CONSTRAINT chk_material_qty_range CHECK (max_qty >= min_qty),
    CONSTRAINT chk_material_current_qty CHECK (current_qty >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS inbound_record (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    material_id INT UNSIGNED NOT NULL,
    qty INT NOT NULL,
    in_date DATE NOT NULL,
    operator VARCHAR(50) NOT NULL DEFAULT '',
    remark VARCHAR(255) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_inbound_material_date (material_id, in_date),
    KEY idx_inbound_date (in_date),
    CONSTRAINT fk_inbound_material
        FOREIGN KEY (material_id) REFERENCES material (id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_inbound_qty CHECK (qty > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS outbound_record (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    material_id INT UNSIGNED NOT NULL,
    qty INT NOT NULL,
    out_date DATE NOT NULL,
    operator VARCHAR(50) NOT NULL DEFAULT '',
    remark VARCHAR(255) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_outbound_material_date (material_id, out_date),
    KEY idx_outbound_date (out_date),
    CONSTRAINT fk_outbound_material
        FOREIGN KEY (material_id) REFERENCES material (id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_outbound_qty CHECK (qty > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS stocktake_record (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    material_id INT UNSIGNED NOT NULL,
    actual_qty INT NOT NULL,
    diff_qty INT NOT NULL,
    check_date DATE NOT NULL,
    operator VARCHAR(50) NOT NULL DEFAULT '',
    remark VARCHAR(255) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_stocktake_material_date (material_id, check_date),
    KEY idx_stocktake_date (check_date),
    CONSTRAINT fk_stocktake_material
        FOREIGN KEY (material_id) REFERENCES material (id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_stocktake_actual_qty CHECK (actual_qty >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE OR REPLACE VIEW v_stock_alert AS
SELECT
    id,
    code,
    name,
    spec,
    unit,
    supplier,
    current_qty,
    min_qty,
    max_qty,
    CASE
        WHEN current_qty <= min_qty THEN '需订货'
        WHEN current_qty >= max_qty THEN '库存过高'
        ELSE '正常'
    END AS stock_status
FROM material;

-- 提示：当前库存 current_qty 只由 services/inventory.py 中的事务方法修改。
-- 不在数据库层直接写触发器，是为了让“校验 + 改库存 + 写流水”在同一事务中可见、可调试。
