"""生成仅供当前构建使用的 Maven 配置，凭据只从环境读取。"""

import os
from pathlib import Path
import stat
import sys
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET


class SettingsError(ValueError):
    """可安全展示的配置错误；不包含调用方输入。"""


def _proxy(environment):
    value = environment.get("HTTP_PROXY") or environment.get("HTTPS_PROXY")
    if not value:
        return None
    try:
        parsed = urlsplit(value)
        if (
            parsed.scheme != "http"
            or not parsed.hostname
            or parsed.port is None
            or not 1 <= parsed.port <= 65535
            or parsed.username is not None
            or parsed.password is not None
            or parsed.path
            or parsed.query
            or parsed.fragment
            or any(character.isspace() for character in value)
            or any(character in value for character in "\\?#")
        ):
            raise ValueError
        return parsed.hostname, parsed.port
    except ValueError:
        raise SettingsError("Maven 代理地址须为无认证的 http://host:port。") from None


def _settings_xml(environment):
    actor = environment.get("GITHUB_ACTOR", "")
    token = environment.get("GITHUB_TOKEN", "")
    if not actor.strip() or not token.strip():
        raise SettingsError("缺少 Maven 认证环境变量。")
    proxy = _proxy(environment)
    root = ET.Element("settings", xmlns="http://maven.apache.org/SETTINGS/1.0.0")
    if proxy:
        entry = ET.SubElement(ET.SubElement(root, "proxies"), "proxy")
        for key, value in (
            ("id", "build-proxy"), ("active", "true"), ("protocol", "http"),
            ("host", proxy[0]), ("port", str(proxy[1])),
        ):
            ET.SubElement(entry, key).text = value
    server = ET.SubElement(ET.SubElement(root, "servers"), "server")
    for key, value in (("id", "github"), ("username", actor), ("password", token)):
        ET.SubElement(server, key).text = value
    profile = ET.SubElement(ET.SubElement(root, "profiles"), "profile")
    ET.SubElement(profile, "id").text = "github"
    repositories = ET.SubElement(profile, "repositories")
    for name, url in (
        ("central", "https://repo.maven.apache.org/maven2"),
        ("github", "https://maven.pkg.github.com/Yggdrasil-Labs/mimir-boot"),
    ):
        repository = ET.SubElement(repositories, "repository")
        ET.SubElement(repository, "id").text = name
        ET.SubElement(repository, "url").text = url
    ET.SubElement(ET.SubElement(root, "activeProfiles"), "activeProfile").text = "github"
    try:
        payload = ET.tostring(root, encoding="utf-8", xml_declaration=True)
        # 同时拒绝不能表示为有效 XML 的控制字符。
        ET.fromstring(payload)
        return payload
    except (ValueError, UnicodeError, ET.ParseError):
        raise SettingsError("Maven 认证配置无效。") from None


def generate_settings(output, environment):
    payload = _settings_xml(environment)
    output = Path(output)
    if not output.is_absolute():
        raise SettingsError("Maven 配置输出必须为绝对路径。")
    descriptor = None
    directory = None
    created = False
    try:
        directory = os.open(output.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        parent = os.fstat(directory)
        if stat.S_IMODE(parent.st_mode) != 0o700 or parent.st_uid != os.getuid():
            raise SettingsError("Maven 配置父目录必须为当前用户的 0700 临时目录。")
        descriptor = os.open(
            output.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
            0o600, dir_fd=directory,
        )
        created = True
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "wb") as stream:
            descriptor = None
            stream.write(payload)
    except BaseException as error:
        if created:
            os.unlink(output.name, dir_fd=directory)
        if isinstance(error, OSError):
            raise SettingsError("Maven 配置写入失败。") from None
        raise
    finally:
        if descriptor is not None:
            os.close(descriptor)
        if directory is not None:
            os.close(directory)


def main():
    if len(sys.argv) != 3 or sys.argv[1] != "--output":
        print("用法：maven_settings.py --output <绝对路径>。", file=sys.stderr)
        return 1
    try:
        generate_settings(sys.argv[2], os.environ)
    except SettingsError as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
