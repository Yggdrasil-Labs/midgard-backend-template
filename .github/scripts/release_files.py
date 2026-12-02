"""发布边界的纯文件操作：安全展开源码，收集普通产物并校验 JAR。"""

import argparse
import hashlib
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import tarfile
import zipfile


def extract(archive, destination):
    destination = Path(destination)
    with tarfile.open(archive, "r:") as source:
        members = source.getmembers()
        names = set()
        for member in members:
            path = PurePosixPath(member.name)
            if (path.is_absolute() or ".." in path.parts or not path.parts
                    or ".git" in path.parts or member.name in names
                    or not (member.isfile() or member.isdir())):
                raise ValueError("源码归档包含不允许的路径或文件类型。")
            names.add(member.name)
        destination.mkdir(parents=True, exist_ok=False)
        for member in members:
            path = destination / member.name
            if member.isdir():
                path.mkdir(parents=True, exist_ok=True)
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                with source.extractfile(member) as payload, path.open("xb") as output:
                    shutil.copyfileobj(payload, output)
                path.chmod(0o755 if member.mode & 0o111 else 0o644)


def _regular(root, path):
    # 不 resolve：每一层都必须是实际目录，不能先跟随候选创建的链接。
    relative = path.relative_to(root)
    current = root
    for part in relative.parts[:-1]:
        if not stat.S_ISDIR(current.lstat().st_mode):
            raise ValueError("产物路径包含链接或非目录。")
        current = current / part
    if not stat.S_ISDIR(current.lstat().st_mode) or not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError("产物必须为普通文件且路径不得包含链接。")


def _jar(path):
    with zipfile.ZipFile(path) as jar:
        manifests = [entry for entry in jar.infolist() if entry.filename == "META-INF/MANIFEST.MF"]
        if len(manifests) != 1 or manifests[0].file_size > 1024 * 1024:
            raise ValueError("发布 JAR 需要唯一且大小合理的清单。")
        manifest = jar.read(manifests[0]).decode("utf-8").replace("\r\n", "\n")
    main_section = manifest.split("\n\n", 1)[0]
    if not re.search(r"^Main-Class: \S", main_section, re.MULTILINE):
        raise ValueError("发布 JAR 清单主段缺少 Main-Class。")


def collect(source, output, reports_only=False):
    source, output = Path(source), Path(output)
    patterns = ("*/target/surefire-reports/TEST-*.xml", "*/target/site/jacoco/jacoco.xml",
                "*/target/mimir-quality/**/pmd.xml", "*/target/mimir-quality/**/cpd.xml")
    for pattern in patterns:
        for report in source.glob(pattern):
            _regular(source, report)
            target = output / "reports" / report.relative_to(source)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(report, target)
    if reports_only:
        return ""
    # 跳过 Docker 时也必须检查唯一 JAR 及其全部父目录。
    jars = list(source.glob("start/target/start-*-exec.jar"))
    if len(jars) != 1:
        raise ValueError("发布需要唯一的 start/target/start-*-exec.jar。")
    _regular(source, jars[0])
    _jar(jars[0])
    image = output / "image"
    image.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(jars[0], image / "app.jar")
    with (image / "app.jar").open("rb") as payload:
        return hashlib.file_digest(payload, "sha256").hexdigest()


def verify(image, digest):
    image = Path(image)
    if not re.fullmatch(r"[0-9a-f]{64}", digest) or sorted(p.name for p in image.iterdir()) != ["app.jar"]:
        raise ValueError("镜像上下文或 JAR 摘要无效。")
    path = image / "app.jar"
    _regular(image, path)
    with path.open("rb") as payload:
        actual = hashlib.file_digest(payload, "sha256").hexdigest()
    if actual != digest:
        raise ValueError("JAR 与本次通过门禁的产物不一致。")
    _jar(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("extract", "collect", "reports", "verify"))
    parser.add_argument("source")
    parser.add_argument("destination")
    args = parser.parse_args()
    if args.operation == "extract":
        extract(args.source, args.destination)
    elif args.operation == "verify":
        verify(args.source, args.destination)
    else:
        print(collect(args.source, args.destination, args.operation == "reports"))


if __name__ == "__main__":
    main()
