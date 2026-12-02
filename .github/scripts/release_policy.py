"""纯版本解析与共享发布状态判定，不执行外部操作。"""

import argparse
from collections import Counter
import json
import re
import sys


_VERSION = re.compile(r"(?:v)?(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\Z")
_MAIN_REVISION = re.compile(
    r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(-SNAPSHOT)?\Z"
)
_DIGEST = re.compile(r"sha256:[0-9a-f]{64}\Z")
_VERSION_LABEL = "org.opencontainers.image.version"


def _parse_version(value):
    if not isinstance(value, str):
        raise ValueError("version must be a string")
    match = _VERSION.fullmatch(value)
    if match is None:
        raise ValueError("expected a canonical three-part release version")
    parts = tuple(int(part) for part in match.groups())
    return ".".join(str(part) for part in parts), parts


def normalize_version(value):
    version, parts = _parse_version(value)
    return {
        "version": version,
        "tag": "v" + version,
        "next_revision": f"{parts[0]}.{parts[1]}.{parts[2] + 1}-SNAPSHOT",
    }


def decide(version, main_revision, latest_version):
    release, release_parts = _parse_version(version)
    if not isinstance(main_revision, str):
        raise ValueError("main revision must be a string")
    main_match = _MAIN_REVISION.fullmatch(main_revision)
    if main_match is None:
        raise ValueError("expected a canonical main revision, optionally -SNAPSHOT")
    main_parts = tuple(int(part) for part in main_match.groups()[:3])
    next_revision = f"{release_parts[0]}.{release_parts[1]}.{release_parts[2] + 1}-SNAPSHOT"

    if latest_version == "absent":
        latest_parts = None
    else:
        _, latest_parts = _parse_version(latest_version)

    if latest_parts is not None and latest_parts > release_parts:
        update_main, promote_latest, reason = False, False, "newer_latest"
    elif main_revision == next_revision:
        update_main, promote_latest, reason = False, True, "retry"
    elif release_parts >= main_parts:
        update_main, promote_latest, reason = True, True, "advance"
    else:
        update_main, promote_latest, reason = False, False, "historical"

    return {
        "update_main": update_main,
        "promote_latest": promote_latest,
        "next_revision": next_revision,
        "reason": reason,
    }


def decide_with_github_latest(version, main_revision, latest_version, github_latest_version="absent"):
    """以Registry与GitHub Latest中较高的可信版本作保护值。"""
    candidates = []
    for candidate in (latest_version, github_latest_version):
        if candidate != "absent":
            _, parts = _parse_version(candidate)
            candidates.append((parts, candidate))
    highest = max(candidates, default=None)
    return decide(version, main_revision, highest[1] if highest else "absent")


def validate_digest(digest):
    if not isinstance(digest, str) or _DIGEST.fullmatch(digest) is None:
        raise ValueError("expected a sha256 digest with 64 lowercase hexadecimal characters")
    return digest


def inspect_latest(metadata):
    """从 buildx inspect JSON 提取可信版本与 digest。"""
    if not isinstance(metadata, dict):
        raise ValueError("inspect metadata must be an object")
    manifest = metadata.get("manifest")
    image = metadata.get("image")
    if not isinstance(manifest, dict) or not isinstance(image, (dict, list)):
        raise ValueError("inspect metadata must include manifest and image objects")
    digest = validate_digest(manifest.get("digest"))

    descriptors = manifest.get("manifests")
    if descriptors is None:
        if not isinstance(image, dict) or "config" not in image:
            raise ValueError("single-image manifest requires one image config object")
        runnable_descriptors = None
        configs = [image]
    else:
        if not isinstance(descriptors, list):
            raise ValueError("manifest descriptors must be a list")
        runnable_descriptors = [item for item in descriptors if not _is_attestation(item)]
        if isinstance(image, dict) and "config" in image:
            configs = [image]
        else:
            configs = list(image.values()) if isinstance(image, dict) else image
        if len(configs) != len(runnable_descriptors):
            raise ValueError("manifest platform count does not match image config count")

    versions = []
    config_platforms = []
    for config in configs:
        if not isinstance(config, dict):
            raise ValueError("image config must be an object")
        config_platforms.append(_platform_key(config))
        labels = config.get("config", {}).get("Labels") if isinstance(config.get("config"), dict) else None
        if not isinstance(labels, dict) or _VERSION_LABEL not in labels:
            raise ValueError("image config is missing the version label")
        version, _ = _parse_version(labels[_VERSION_LABEL])
        versions.append(version)
    if runnable_descriptors is not None:
        descriptor_platforms = []
        for descriptor in runnable_descriptors:
            if not isinstance(descriptor, dict):
                raise ValueError("manifest descriptor must be an object")
            platform = descriptor.get("platform")
            if not isinstance(platform, dict):
                raise ValueError("unknown non-attestation platform in manifest")
            descriptor_platforms.append(_platform_key(platform))
        if Counter(descriptor_platforms) != Counter(config_platforms):
            raise ValueError("manifest platforms do not match image config platforms")
    if not versions:
        raise ValueError("image index has no runnable platform configs")
    if len(set(versions)) != 1:
        raise ValueError("platform image versions do not agree")
    return {"version": versions[0], "digest": digest}


def _platform_key(platform):
    os_name, architecture = platform.get("os"), platform.get("architecture")
    variant = platform.get("variant")
    if not os_name or not architecture or os_name == "unknown" or architecture == "unknown":
        raise ValueError("unknown non-attestation platform")
    if variant is not None and (not isinstance(variant, str) or not variant):
        raise ValueError("invalid platform variant")
    if architecture == "arm64" and variant in {"8", "v8", "v8.0"}:
        variant = None
    elif architecture == "amd64" and variant == "v1":
        variant = None
    return os_name, architecture, variant


def _is_attestation(descriptor):
    if not isinstance(descriptor, dict):
        raise ValueError("manifest descriptor must be an object")
    annotations = descriptor.get("annotations", {})
    if not isinstance(annotations, dict):
        raise ValueError("descriptor annotations must be an object")
    return annotations.get("vnd.docker.reference.type") == "attestation-manifest"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    normalize_parser = subparsers.add_parser("normalize")
    normalize_parser.add_argument("--version", required=True)
    decide_parser = subparsers.add_parser("decide")
    decide_parser.add_argument("--version", required=True)
    decide_parser.add_argument("--main-revision", required=True)
    decide_parser.add_argument("--latest-version", required=True)
    decide_parser.add_argument("--github-latest-version", default="absent")
    inspect_parser = subparsers.add_parser("inspect-latest")
    digest_parser = subparsers.add_parser("validate-digest")
    digest_parser.add_argument("--digest", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "normalize":
            result = normalize_version(args.version)
        elif args.command == "decide":
            result = decide_with_github_latest(
                args.version, args.main_revision, args.latest_version,
                args.github_latest_version,
            )
        elif args.command == "inspect-latest":
            result = inspect_latest(json.load(sys.stdin))
        else:
            result = {"digest": validate_digest(args.digest)}
    except (ValueError, json.JSONDecodeError) as error:
        print(f"release policy: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
