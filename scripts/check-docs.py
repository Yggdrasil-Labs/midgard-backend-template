#!/usr/bin/env python3
"""CI/本地复用的文档门禁，只依赖 Python 3.10+ 标准库。

检查当前 Markdown 的本地链接、标题片段、索引可达性及实际版本/需求入口。
排除构建目录、CHANGELOG 与归档正文；代码示例和历史记录不作当前承诺。
已检出的登记同级项目一并检查；--check-siblings 还要求被引用的同级项目已检出。
"""

import argparse
import html
import os
import re
import unicodedata
from pathlib import Path
from urllib.parse import unquote, urlsplit


SIBLING_PROJECTS = {"asgard-frontend-template"}


def blank(text):
    return re.sub(r"[^\n]", " ", text)


def prose(text):
    """保留行号，排除注释、围栏和缩进代码示例。"""
    lines = []
    fence = None
    list_indents = []
    for original in text.splitlines(keepends=True):
        line = original.expandtabs(4)
        indent = len(line) - len(line.lstrip(" "))
        if fence:
            # 列表容器结束时，其中未闭合的围栏也结束；代码内容不建立列表上下文。
            if line.strip() and indent < fence[2]:
                fence = None
            else:
                if re.fullmatch(r" {0,3}" + re.escape(fence[0]) +
                                r"{" + str(fence[1]) + r",}\s*", line[fence[2]:]):
                    fence = None
                lines.append(blank(original))
                continue
        if not line.strip():
            lines.append(original)
            continue
        while list_indents and indent < list_indents[-1]:
            list_indents.pop()
        base = list_indents[-1] if list_indents else 0
        content = line[base:]
        item = re.match(r"^ {0,3}(?:[-+*]|\d{1,9}[.)])(?P<padding> +|(?=\n|$))", content)
        while item:
            padding = len(item["padding"])
            # 列表后的 1 至 4 格属于内容缩进；更多空格可开启列表内代码块。
            base += item.end() if 0 < padding <= 4 else item.start("padding") + 1
            list_indents.append(base)
            content = line[base:]
            item = re.match(r"^ {0,3}(?:[-+*]|\d{1,9}[.)])(?P<padding> +|(?=\n|$))", content)
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", content)
        if marker:
            fence = (marker[1][0], len(marker[1]), base)
            lines.append(blank(original))
        else:
            lines.append(blank(original) if content.startswith("    ") else original)
    return re.sub(r"<!--[\s\S]*?-->", lambda m: blank(m[0]), "".join(lines))


def links(text):
    """支持普通链接、图片与引用链接；不联网检查 URL。"""
    text = re.sub(r"(`+)([\s\S]*?)\1(?!`)", lambda m: blank(m[0]), text)
    definition = re.compile(r"^ {0,3}\[([^]\n]+)\]:[ \t]*(?:<([^>\n]+)>|(\S+))", re.M)
    references = {}
    found = []
    for match in definition.finditer(text):
        references[" ".join(match[1].casefold().split())] = match[2] or match[3]
        found.append((match.start(), match[2] or match[3]))
    text = definition.sub(lambda m: blank(m[0]), text)
    inline = re.compile(
        r"!?\[(?:\\.|[^\[\]\n]|\[[^]\n]*\])*\]\(\s*"
        r"(<[^>\n]*>|(?:\\.|[^()\s]|\([^()\n]*\))*)"
        r"(?:[ \t]+(?:\"[^\"\n]*\"|'[^'\n]*'|\([^\n)]*\)))?\s*\)"
    )
    for match in inline.finditer(text):
        found.append((match.start(), match[1].removeprefix("<").removesuffix(">")))
    remaining = inline.sub(lambda m: blank(m[0]), text)
    undefined = []
    # 完整和折叠引用的两组方括号必须相邻；单组方括号也可以是普通文字。
    for match in re.finditer(r"(?<!\\)!?\[((?:\\.|[^\[\]\\\n])+)\](?:\[((?:\\.|[^\[\]\\\n])*)\])?", remaining):
        explicit = match[2] is not None
        label = match[2] or match[1]
        target = references.get(" ".join(label.casefold().split()))
        if target is not None:
            found.append((match.start(), target))
        elif explicit:
            undefined.append((text.count("\n", 0, match.start()) + 1, label))
    resolved = [(text.count("\n", 0, offset) + 1, html.unescape(target))
                for offset, target in sorted(found)]
    return resolved, undefined


def markdown_files(root):
    excluded = {"target", "node_modules", "dist", "build", "logs", "openspec"}
    for directory, children, files in os.walk(root):
        children[:] = sorted(name for name in children if name not in excluded
                             and (not name.startswith(".") or name == ".github"))
        for name in sorted(files):
            if name.lower().endswith(".md"):
                yield Path(directory) / name


def historical(path):
    return path.name == "CHANGELOG.md" or (
        path.parts[:2] == ("docs", "archive") and path != Path("docs/archive/index.md")
    )


def anchors(text):
    """GitHub 风格标题片段（含重复后缀）与显式 HTML id/name。"""
    text = prose(text)
    result = set(re.findall(r"<[^>]*\b(?:id|name)=[\"']([^\"']+)[\"'][^>]*>", text))
    previous = ""
    for line in text.splitlines():
        heading = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        title = heading[1] if heading else None
        if re.match(r"^ {0,3}(=+|-+)\s*$", line) and previous.strip():
            title = previous.strip()
        previous = line
        if title is None:
            continue
        title = re.sub(r"!?\[([^]]*)\]\([^)]*\)", r"\1", title)
        title = html.unescape(re.sub(r"<[^>]*>", "", title)).lower()
        title = title.replace("`", "").replace("*", "")
        slug = "".join(char for char in title if char in "-_" or char.isspace()
                       or unicodedata.category(char)[0] in "LNM")
        slug = re.sub(r"\s", "-", slug)
        candidate, suffix = slug, 0
        while candidate in result:
            suffix += 1
            candidate = f"{slug}-{suffix}"
        result.add(candidate)
    return result


def index_errors(root, files, edges):
    errors = []
    for location in ("docs/index.md", "docs/active/index.md", "docs/archive/index.md"):
        if not (root / location).is_file():
            errors.append(f"{location}:1: missing index")
    for area in ("active", "archive"):
        directory = root / "docs" / area
        if not directory.is_dir():
            continue
        index = directory / "index.md"
        for version in sorted(directory.iterdir()):
            if not version.is_dir() or version.name.startswith("."):
                continue
            if not re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", version.name):
                errors.append(f"{index.relative_to(root)}:1: invalid version directory: {version.name}")
                continue
            release = version / "release.md"
            if not release.is_file():
                errors.append(f"{release.relative_to(root)}:1: missing release.md")
            if release not in edges.get(index, set()):
                errors.append(f"{index.relative_to(root)}:1: version is not indexed: {version.name}")
            if area == "archive":
                continue
            for requirement in sorted(version.iterdir()):
                if not requirement.is_dir() or not any(requirement.rglob("*.md")):
                    continue
                plan = requirement / "plan.md"
                if not plan.is_file():
                    errors.append(f"{release.relative_to(root)}:1: requirement has no plan.md: {requirement.name}")
                if plan not in edges.get(release, set()):
                    errors.append(f"{release.relative_to(root)}:1: requirement is not indexed: {requirement.name}")
    reached = set()
    pending = [root / "docs/index.md"]
    while pending:
        source = pending.pop()
        if source in reached:
            continue
        reached.add(source)
        pending.extend(edges.get(source, set()) - reached)
    for source in files:
        if source.is_relative_to(root / "docs") and source not in reached:
            errors.append(f"docs/index.md:1: unreachable from docs/index.md: {source.relative_to(root)}")
    return errors


def check(root, check_siblings=False):
    errors = []
    files = [file for file in markdown_files(root) if not historical(file.relative_to(root))]
    anchor_cache = {}
    edges = {}
    count, skipped = 0, 0
    for source in files:
        resolved, undefined = links(prose(source.read_text(encoding="utf-8")))
        for line, label in undefined:
            errors.append(f"{source.relative_to(root)}:{line}: undefined reference: {label}")
        for line, target in resolved:
            url = urlsplit(target)
            if url.scheme or url.netloc:
                continue
            path = unquote(re.sub(r"\\([\\()`*{}\[\]<>#+.!_ -])", r"\1", url.path))
            destination = (source if not path else root / path.lstrip("/")
                           if path.startswith("/") else source.parent / path).resolve()
            if not destination.is_relative_to(root):
                sibling = next((root.parent / name for name in SIBLING_PROJECTS
                                if destination.is_relative_to(root.parent / name)), None)
                if sibling is None:
                    errors.append(f"{source.relative_to(root)}:{line}: unregistered external path: {target}")
                    continue
                if not sibling.exists() and not check_siblings:
                    skipped += 1
                    continue
            count += 1
            if not destination.exists():
                errors.append(f"{source.relative_to(root)}:{line}: missing target: {target}")
                continue
            if destination.is_dir():
                destination = next((destination / name for name in ("index.md", "README.md")
                                    if (destination / name).is_file()), destination)
            if destination.suffix.lower() == ".md" and destination.is_file():
                if destination.is_relative_to(root):
                    edges.setdefault(source, set()).add(destination)
            if url.fragment and destination.suffix.lower() == ".md" and destination.is_file():
                if destination not in anchor_cache:
                    anchor_cache[destination] = anchors(destination.read_text(encoding="utf-8"))
                if unquote(url.fragment) not in anchor_cache[destination]:
                    errors.append(f"{source.relative_to(root)}:{line}: missing fragment: {target}")
    errors.extend(index_errors(root, files, edges))
    return files, count, skipped, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--check-siblings", action="store_true",
                        help="要求文档引用的登记同级项目已检出，并校验其目标")
    args = parser.parse_args()
    root = args.root.resolve()
    files, count, skipped, errors = check(root, args.check_siblings)
    for error in errors:
        print(error)
    print(f"Docs check: {len(files)} Markdown files, {count} local links, "
          f"{skipped} out-of-repository links skipped, {len(errors)} errors")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
