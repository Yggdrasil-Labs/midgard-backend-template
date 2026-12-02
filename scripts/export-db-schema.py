#!/usr/bin/env python3
"""从 Start 的 Flyway SQL 离线推导最终结构；仅支持本项目当前使用的 DDL 形式。"""

import argparse
import datetime
import hashlib
from pathlib import Path
import re
import tempfile


ROOT = Path(__file__).resolve().parent.parent
IDENTIFIER = r"[A-Za-z_][A-Za-z0-9_]*"
COLUMN = re.compile(
    rf"`({IDENTIFIER})` (BIGINT|INT|DATETIME|VARCHAR\([1-9][0-9]*\))"
    r"((?: NOT NULL)?(?: AUTO_INCREMENT)?"
    r"(?: DEFAULT (?:NULL|[0-9]+|'(?:[^'\\]|'')*'|CURRENT_TIMESTAMP))?"
    r"(?: ON UPDATE CURRENT_TIMESTAMP)?)")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def column(definition):
    match = COLUMN.fullmatch(definition)
    require(match, f"不支持的列定义：{definition}")
    name, kind, constraints = match.groups()
    return [name, kind, constraints.strip() or "无显式列约束"]


def declarations(lines, terminator):
    require(lines and lines[-1].endswith(terminator), "不支持的语句结束形式")
    require(all(line.endswith(",") for line in lines[:-1]), "声明须各占一行并用逗号分隔")
    return [line[:-1] for line in lines[:-1]] + [lines[-1][:-len(terminator)] if terminator else lines[-1]]


def apply(sql, tables):
    lines = [line.strip() for line in sql.splitlines() if line.strip() and not line.strip().startswith("-- ")]
    require(len(lines) >= 2, "不支持空迁移或单行语句")
    create = re.fullmatch(rf"CREATE TABLE IF NOT EXISTS `({IDENTIFIER})` \(", lines[0])
    if create:
        name = create[1]
        require(name not in tables, f"重复建表：{name}")
        options = re.fullmatch(rf"\) ENGINE=({IDENTIFIER}) DEFAULT CHARSET=({IDENTIFIER}) COLLATE=({IDENTIFIER});", lines[-1])
        require(options, "不支持的表选项或包含多条语句")
        table = {"columns": [], "indexes": [], "options": options.groups()}
        for definition in declarations(lines[1:-1], ""):
            index = re.fullmatch(
                rf"(PRIMARY KEY|UNIQUE INDEX `({IDENTIFIER})`|INDEX `({IDENTIFIER})`)"
                rf" \((`{IDENTIFIER}`(?:, `{IDENTIFIER}`)*)\)", definition)
            if index:
                kind = "主键" if index[1] == "PRIMARY KEY" else "唯一索引" if index[2] else "普通索引"
                table["indexes"].append([index[2] or index[3] or "PRIMARY", kind,
                                         re.findall(rf"`({IDENTIFIER})`", index[4])])
            else:
                table["columns"].append(column(definition))
        tables[name] = table
    else:
        alter = re.fullmatch(rf"ALTER TABLE `({IDENTIFIER})`", lines[0])
        require(alter and alter[1] in tables, "不支持的迁移语句或未知表")
        table = tables[alter[1]]
        for operation in declarations(lines[1:], ";"):
            rename = re.fullmatch(rf"RENAME COLUMN `({IDENTIFIER})` TO `({IDENTIFIER})`", operation)
            if rename:
                old, new = rename.groups()
                names = [item[0] for item in table["columns"]]
                require(old in names and new not in names, f"无效列重命名：{old} → {new}")
                table["columns"][names.index(old)][0] = new
                for index in table["indexes"]:
                    index[2] = [new if item == old else item for item in index[2]]
            else:
                require(operation.startswith("ADD COLUMN "), f"不支持的 ALTER 操作：{operation}")
                table["columns"].append(column(operation.removeprefix("ADD COLUMN ")))
    for table in tables.values():
        names = [item[0] for item in table["columns"]]
        require(len(set(names)) == len(names), "存在重复字段")
        indexes = table["indexes"]
        require(len({item[0] for item in indexes}) == len(indexes), "存在重复索引")
        require(all(set(item[2]) <= set(names) for item in indexes), "索引引用未知字段")


def cell(value):
    return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("|", "\\|")


def markdown_table(headers, rows):
    return ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |",
            *("| " + " | ".join(map(cell, row)) + " |" for row in rows), ""]


def render():
    sources = []
    for path in (ROOT / "start/src/main/resources/db/migration").rglob("*.sql"):
        match = re.fullmatch(r"V([1-9][0-9]*)__[a-z0-9_]+\.sql", path.name)
        require(match and path.parent == ROOT / "start/src/main/resources/db/migration",
                f"不支持的迁移文件命名或子目录：{path.name}")
        sources.append((int(match[1]), path, path.read_bytes().replace(b"\r\n", b"\n")))
    sources.sort()
    require(sources and len({item[0] for item in sources}) == len(sources), "迁移缺失或版本重复")
    tables = {}
    for _, path, content in sources:
        try:
            apply(content.decode("utf-8"), tables)
        except ValueError as failure:
            raise ValueError(f"{path.name}: {failure}") from failure
    lines = ["数据源: `start/src/main/resources/db/migration/`（唯一 Flyway SQL 源）",
             f"条目数: {sum(len(table['columns']) for table in tables.values())}（字段）", "",
             "# 数据库结构", "", "> 由 [export-db-schema.py](../../scripts/export-db-schema.py) 自动生成，禁止手动编辑。", "",
             f"按 V{sources[0][0]} 至 V{sources[-1][0]} 顺序离线推导，展示最终字段、约束和索引。",
             "该文档未执行 MySQL 或 Flyway，不构成真实数据库迁移与运行验收证据。", "",
             "刷新：`python3 scripts/export-db-schema.py`；校验：`python3 scripts/export-db-schema.py --check`。",
             "仅支持当前迁移使用的 CREATE TABLE、ALTER TABLE RENAME COLUMN / ADD COLUMN；",
             "新增其他 DDL 形式时会失败并保留已有文档，须同步扩展生成器。输入不变时保留生成日期。", "",
             "## 迁移输入", "", *markdown_table(("文件", "SHA-256（LF 换行）"), [
                 (f"[{path.name}](../../{path.relative_to(ROOT).as_posix()})", hashlib.sha256(content).hexdigest())
                 for _, path, content in sources])]
    for name, table in tables.items():
        engine, charset, collation = table["options"]
        lines += [f"## {name}", "", f"引擎：`{engine}`；字符集：`{charset}`；排序规则：`{collation}`。", "",
                  "### 字段", "", *markdown_table(("字段", "类型", "列约束 / 默认值"), table["columns"]),
                  "### 索引与表约束", "", *markdown_table(("名称", "类型", "字段（顺序）"),
                    [(index, kind, ", ".join(columns)) for index, kind, columns in table["indexes"]])]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="只检查生成物是否与 SQL 一致，不写入文件")
    parser.add_argument("--output", type=Path, default=ROOT / "docs/generated/db-schema.md")
    args = parser.parse_args()
    try:
        body = render()
        previous = args.output.read_text(encoding="utf-8") if args.output.is_file() else ""
        date, _, existing = previous.partition("\n")
        if re.fullmatch(r"最后生成: \d{4}-\d{2}-\d{2}", date) and existing == body:
            print("数据库结构文档与迁移一致。")
            return
        require(not args.check, "数据库结构文档缺失或过期，请运行 python3 scripts/export-db-schema.py 刷新。")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=args.output.parent,
                                             prefix=".db-schema-", delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(f"最后生成: {datetime.date.today()}\n" + body)
            temporary.chmod(0o644)
            temporary.replace(args.output)
        finally:
            if temporary:
                temporary.unlink(missing_ok=True)
        print(f"已生成 {args.output}")
    except (ValueError, OSError) as failure:
        parser.exit(1, f"{failure}\n")


if __name__ == "__main__":
    main()
