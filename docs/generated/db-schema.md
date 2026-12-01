最后生成: 2026-12-01
数据源: `start/src/main/resources/db/migration/`（唯一 Flyway SQL 源）
条目数: 10（字段）

# 数据库结构

> 由 [export-db-schema.py](../../scripts/export-db-schema.py) 自动生成，禁止手动编辑。

按 V1 至 V2 顺序离线推导，展示最终字段、约束和索引。
该文档未执行 MySQL 或 Flyway，不构成真实数据库迁移与运行验收证据。

刷新：`python3 scripts/export-db-schema.py`；校验：`python3 scripts/export-db-schema.py --check`。
仅支持当前迁移使用的 CREATE TABLE、ALTER TABLE RENAME COLUMN / ADD COLUMN；
新增其他 DDL 形式时会失败并保留已有文档，须同步扩展生成器。输入不变时保留生成日期。

## 迁移输入

| 文件 | SHA-256（LF 换行） |
| --- | --- |
| [V1__create_customer.sql](../../start/src/main/resources/db/migration/V1__create_customer.sql) | c6c5375c3e5e58158bb67572c78b7e80062a876fa2f18d166ed09e54732aa94e |
| [V2__customer_audit_and_version.sql](../../start/src/main/resources/db/migration/V2__customer_audit_and_version.sql) | 79b35aa2b5366184df3fc4357791c6ed2d0291db91e7ee79987870547b89babc |

## customer

引擎：`InnoDB`；字符集：`utf8mb4`；排序规则：`utf8mb4_0900_ai_ci`。

### 字段

| 字段 | 类型 | 列约束 / 默认值 |
| --- | --- | --- |
| id | BIGINT | NOT NULL AUTO_INCREMENT |
| name | VARCHAR(50) | NOT NULL |
| email | VARCHAR(100) | NOT NULL |
| phone | VARCHAR(20) | DEFAULT NULL |
| status | VARCHAR(20) | NOT NULL DEFAULT 'ACTIVE' |
| create_time | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP |
| update_time | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP |
| create_by | VARCHAR(64) | NOT NULL DEFAULT 'system' |
| update_by | VARCHAR(64) | NOT NULL DEFAULT 'system' |
| version | INT | NOT NULL DEFAULT 0 |

### 索引与表约束

| 名称 | 类型 | 字段（顺序） |
| --- | --- | --- |
| PRIMARY | 主键 | id |
| idx_email | 唯一索引 | email |
| idx_status | 普通索引 | status |
