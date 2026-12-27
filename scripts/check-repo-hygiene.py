#!/usr/bin/env python3
"""仓库卫生门禁，只依赖 Python 3.10+ 标准库。

检查项：
1. GitHub Actions：.github/workflows/*.{yml,yaml} 中外部 uses: 必须固定 40 位 commit SHA。
2. Dependabot：.github/dependabot.yml 中 maven 生态禁止出现已淘汰依赖家族，
   且 ignore 条目必须命中当前 POM 中声明的坐标。
"""

import argparse
import fnmatch
import re
import xml.etree.ElementTree as ET
from pathlib import Path

SHA_PINNED_RE = re.compile(r"@([0-9a-f]{40})$")
USES_RE = re.compile(r"^\s*(?:-\s*)?uses:\s*['\"]?([^'\"#\s]+)['\"]?")

BANNED_DEPENDABOT_PATTERNS = (
    "com.alibaba.cola:*",
    "cn.hutool:*",
    "com.alibaba:fastjson*",
    "com.alibaba.fastjson2:*",
    "javax.*:*",
    "com.github.spotbugs:*",
    "org.testcontainers:*",
    "com.h2database:*",
    "junit:*",
)


def local_tag(tag):
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def child_text(elem, name):
    for child in elem:
        if local_tag(child.tag) == name and child.text:
            return child.text.strip()
    return None


def collect_pom_coords(root):
    """收集根与子模块 POM 中声明的 parent / dependency / plugin 坐标。"""
    coords = set()
    pom_files = [root / "pom.xml"] + sorted(root.glob("*/pom.xml"))
    for pom in pom_files:
        if not pom.is_file():
            continue
        tree = ET.parse(pom)
        xml_root = tree.getroot()
        for elem in xml_root.iter():
            tag = local_tag(elem.tag)
            if tag == "parent":
                gid = child_text(elem, "groupId")
                aid = child_text(elem, "artifactId")
                if gid and aid:
                    coords.add(f"{gid}:{aid}")
            elif tag == "dependency":
                gid = child_text(elem, "groupId")
                aid = child_text(elem, "artifactId")
                if gid and aid:
                    coords.add(f"{gid}:{aid}")
            elif tag == "plugin":
                gid = child_text(elem, "groupId") or "org.apache.maven.plugins"
                aid = child_text(elem, "artifactId")
                if aid:
                    coords.add(f"{gid}:{aid}")
    return coords


def check_workflows(root):
    errors = []
    wf_dir = root / ".github" / "workflows"
    if not wf_dir.is_dir():
        return 0, errors
    wf_files = sorted(list(wf_dir.glob("*.yml")) + list(wf_dir.glob("*.yaml")))
    checked = 0
    for wf in wf_files:
        rel = wf.relative_to(root)
        for lineno, line in enumerate(wf.read_text(encoding="utf-8").splitlines(), start=1):
            stripped = line.lstrip()
            if stripped.startswith("#"):
                continue
            match = USES_RE.match(line)
            if not match:
                continue
            target = match.group(1)
            if target.startswith("./") or target.startswith("Yggdrasil-Labs/.github/"):
                continue
            checked += 1
            if not SHA_PINNED_RE.search(target):
                errors.append(
                    f'{rel}:{lineno}: unpinned GitHub Action "{target}" — '
                    "外部 Action 必须固定 40 位 commit SHA（格式：owner/action@<40-char-sha> # vX.Y.Z），"
                    "禁止使用可变 tag 或分支名。"
                )
    return checked, errors


def check_dependabot(root, pom_coords):
    dep_file = root / ".github" / "dependabot.yml"
    if not dep_file.is_file():
        return 0, []
    rel = dep_file.relative_to(root)
    lines = dep_file.read_text(encoding="utf-8").splitlines()
    errors = []
    checked = 0

    in_maven = False
    entry_indent = 4
    patterns_indent = 8
    section = None  # "ignore" | "groups" | None
    in_patterns = False

    for lineno, raw in enumerate(lines, start=1):
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))

        eco_match = re.match(r"^(?:-\s*)?package-ecosystem:\s*['\"]?([^'\"#\s]+)['\"]?", stripped)
        if eco_match:
            in_maven = eco_match.group(1) == "maven"
            entry_indent = indent + 2 if stripped.startswith("-") else indent
            section = None
            in_patterns = False
            continue

        if not in_maven:
            continue

        if indent == entry_indent:
            if stripped == "ignore:":
                section = "ignore"
                in_patterns = False
            elif stripped == "groups:":
                section = "groups"
                in_patterns = False
            else:
                section = None
                in_patterns = False
            continue

        if section == "ignore":
            m = re.match(r"^(?:-\s*)?dependency-name:\s*['\"]?([^'\"#\s]+)['\"]?", stripped)
            if m:
                checked += 1
                name = m.group(1)
                if any(fnmatch.fnmatchcase(name, banned) or name == banned for banned in BANNED_DEPENDABOT_PATTERNS):
                    errors.append(
                        f'{rel}:{lineno}: obsolete dependabot ignore "{name}" — '
                        "该项目已淘汰该依赖家族，请删除对应 ignore 规则。"
                    )
                elif not any(fnmatch.fnmatchcase(coord, name) for coord in pom_coords):
                    errors.append(
                        f'{rel}:{lineno}: stale dependabot ignore "{name}" — '
                        "当前根与子模块 POM 中均无匹配坐标，请同步清理或核对 dependency-name。"
                    )
        elif section == "groups":
            if stripped == "patterns:":
                in_patterns = True
                patterns_indent = indent
                continue
            if indent <= patterns_indent and not stripped.startswith("- "):
                in_patterns = False
                continue
            if in_patterns and stripped.startswith("- "):
                m = re.match(r"^-\s*['\"]?([^'\"#\s]+)['\"]?", stripped)
                if m:
                    checked += 1
                    pattern = m.group(1)
                    if any(
                        fnmatch.fnmatchcase(pattern, banned) or pattern == banned
                        for banned in BANNED_DEPENDABOT_PATTERNS
                    ):
                        errors.append(
                            f'{rel}:{lineno}: obsolete dependabot group pattern "{pattern}" — '
                            "该项目已淘汰该依赖家族，请删除对应分组模式。"
                        )

    return checked, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.root.resolve()

    wf_count, wf_errors = check_workflows(root)
    pom_coords = collect_pom_coords(root)
    dep_count, dep_errors = check_dependabot(root, pom_coords)
    errors = wf_errors + dep_errors

    for error in errors:
        print(error)
    print(
        f"Repo hygiene check: {wf_count} external workflow uses, "
        f"{dep_count} dependabot rules ({len(pom_coords)} POM coords), "
        f"{len(errors)} errors"
    )
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
