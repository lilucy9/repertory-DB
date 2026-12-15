-- 初始化数据（可重复执行：已存在的数据不会被覆盖）
-- 运行方式（MySQL 客户端）：
--   SOURCE 数据库路径/sql/seed.sql;
-- 默认管理员：admin / admin123
-- 该账号只用于本地课程设计演示，请不要用于真实系统。

SET NAMES utf8mb4;
USE inventory_db;

INSERT IGNORE INTO users
    (username, password_hash, display_name, role, is_active)
VALUES
    (
        'admin',
        'pbkdf2_sha256$260000$9a66e286f823cb3900890b4ca2951353$281c32bcb781f5c56f2ef63d6eaa43eef00386eebb2360158447800066d410ab',
        '系统管理员',
        'admin',
        1
    );

INSERT IGNORE INTO material
    (code, name, spec, unit, supplier, max_qty, min_qty, current_qty)
VALUES
    ('M001', 'M8×40 螺栓', '不锈钢', '盒', '华东紧固件有限公司', 200, 50, 30),
    ('M002', '6204 轴承', '深沟球轴承', '个', '恒信机电配件厂', 120, 20, 60),
    ('M003', '46号液压油', '18L/桶', '桶', '华东润滑油经营部', 80, 10, 40),
    ('M004', '包装纸箱', '60×40×40cm', '个', '绿源包装有限公司', 300, 80, 150),
    ('M005', '封箱胶带', '宽48mm', '卷', '绿源包装有限公司', 60, 10, 55),
    ('M006', 'A4 打印纸', '70g/500张', '包', '晨光办公用品', 100, 20, 30),
    ('M007', '扫码枪', 'USB接口', '把', '华东办公设备', 20, 3, 8),
    ('M008', '安全帽', 'ABS 黄色', '顶', '安泰劳保用品', 150, 30, 100);
