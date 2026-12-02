#!/usr/bin/env bash
# 固定control SHA的发布编排；远端访问仅使用gh、Git和Docker现有客户端。
set -Eeuo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
OPERATION="${1:-}"
[ "$#" -gt 0 ] && shift
REPO=source VERSION='' SOURCE_SHA='' IMAGE='' DIGEST='' OUTPUT='' SKIP_DOCKER=false PHASE=arguments
while [ "$#" -gt 0 ]; do
    case "$1" in
        --repo|--version|--source-sha|--image|--digest|--output)
            [ "$#" -ge 2 ] || exit 2
            case "$1" in
                --repo) REPO="$2";; --version) VERSION="$2";; --source-sha) SOURCE_SHA="$2";;
                --image) IMAGE="$2";; --digest) DIGEST="$2";; --output) OUTPUT="$2";;
            esac
            shift 2;;
        --skip-docker) SKIP_DOCKER=true; shift;;
        *) echo '发布参数无效。' >&2; exit 2;;
    esac
done
WORK=$(mktemp -d "${RUNNER_TEMP:-/tmp}/midgard-release.XXXXXXXX")
trap 'rm -rf -- "$WORK"' EXIT
log() {
    python3 -c 'import json,sys; print(json.dumps(dict(zip(("stage","phase","version","source_sha","image_digest"),sys.argv[1:]))),file=sys.stderr)' "$1" "$PHASE" "$VERSION" "$SOURCE_SHA" "$DIGEST"
}
# 只处理CLI返回的JSON数据，不承担远端通信或动态执行。
json_field() {
    python3 -c 'import json,sys
value=json.load(sys.stdin)
for key in sys.argv[1].split("."): value=value[key]
if value is None or isinstance(value,(dict,list)): raise SystemExit("JSON字段缺失或类型无效。")
if sys.argv[1]=="id" and (type(value) is not int or value<=0): raise SystemExit("Release身份无效。")
if sys.argv[1]=="tag_name" and (not isinstance(value,str) or not value): raise SystemExit("Release标签无效。")
print(json.dumps(value) if isinstance(value,bool) else value)' "$1"
}
trap 'log failed; exit 1' ERR
trap 'log cancelled; exit 130' INT
trap 'log cancelled; exit 143' TERM
trap 'log cancelled; exit 129' HUP
policy() { python3 "$SCRIPT_DIR/release_policy.py" "$@"; }
git_cmd() {
    local encoded
    encoded=$(printf 'x-access-token:%s' "${GH_TOKEN:?}" | base64 | tr -d '\n')
    # 清空已有多值认证头后再加入一个，仅对当前子进程生效。
    GIT_CONFIG_COUNT=2 GIT_CONFIG_KEY_0=http.https://github.com/.extraheader GIT_CONFIG_VALUE_0='' \
        GIT_CONFIG_KEY_1=http.https://github.com/.extraheader GIT_CONFIG_VALUE_1="AUTHORIZATION: basic $encoded" \
        git -C "$REPO" "$@" 2>"$WORK/git-error"
}
github_api() {
    local endpoint="$1" allow_absent="$2" response status
    shift 2
    if response=$(gh api --hostname github.com --include "$endpoint" "$@" 2>"$WORK/gh-error"); then
        status=$(awk 'NR==1 {print $2}' <<< "$response")
        [[ "$status" == 2[0-9][0-9] ]] || return 1
    else
        status=$(awk 'NR==1 {print $2}' <<< "$response")
        if [ "$allow_absent" = true ] && [ "$status" = 404 ]; then printf 'null\n'; return; fi
        return 1
    fi
    awk 'body {print} /^\r?$/ {body=1}' <<< "$response" | python3 -c 'import json,sys; print(json.dumps(json.load(sys.stdin)))'
}
check_tag() {
    local refs actual tag
    tag=$(policy normalize --version "$VERSION" | json_field tag)
    [[ "$SOURCE_SHA" =~ ^[0-9a-f]{40}$ ]]
    refs=$(git_cmd ls-remote --exit-code origin "refs/tags/$tag" "refs/tags/$tag^{}")
    actual=$(awk -v tag="refs/tags/$tag" '$2==tag {plain=$1} $2==tag"^{}" {peeled=$1} END {print peeled?peeled:plain}' <<< "$refs")
    [ "$actual" = "$SOURCE_SHA" ]
}
pom_xml() {
    # XML读写留给标准库，保留POM其他文本；这里没有网络/发布职责。
    python3 - "$@" <<'PY'
from pathlib import Path
import re,sys,xml.etree.ElementTree as ET
mode,path=sys.argv[1:3]
p=Path(path)
values=ET.parse(p).getroot().findall('./{*}properties/{*}revision')
if len(values)!=1 or not values[0].text:
    raise SystemExit('根POM必须有唯一revision。')
if mode=='read':
    print(values[0].text.strip())
else:
    text,count=re.subn(r'(<revision>)[^<]*(</revision>)',lambda m:m[1]+sys.argv[3]+m[2],p.read_text())
    if count!=1:raise SystemExit('无法唯一更新revision。')
    p.write_text(text)
PY
}
registry_latest() {
    local metadata message
    if metadata=$(docker buildx imagetools inspect "$IMAGE:latest" --format '{{json .}}' 2>"$WORK/docker-error"); then
        policy inspect-latest <<< "$metadata"
    else
        message=$(cat "$WORK/docker-error")
        # 仅接受客户端明确指向该manifest不存在的错误；连接、认证或解析失败均停止。
        if [ "$message" = "ERROR: $IMAGE:latest: not found" ] || [ "$message" = "ERROR: $IMAGE:latest: manifest unknown" ]; then
            printf '{"version":"absent","digest":null}\n'
        else
            return 1
        fi
    fi
}
read_state() {
    git_cmd fetch --no-tags origin +refs/heads/main:refs/remotes/origin/main >/dev/null
    MAIN_SHA=$(git_cmd rev-parse refs/remotes/origin/main)
    git_cmd show "$MAIN_SHA:pom.xml" > "$WORK/main-pom.xml"
    MAIN_REVISION=$(pom_xml read "$WORK/main-pom.xml")
    LATEST_DIGEST='' DOCKER_VERSION=absent GITHUB_VERSION=absent
    if [ "$SKIP_DOCKER" = false ]; then
        local metadata latest
        metadata=$(registry_latest)
        DOCKER_VERSION=$(json_field version <<< "$metadata")
        LATEST_DIGEST=$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("digest") or "")' <<< "$metadata")
        latest=$(github_api "repos/$GITHUB_REPOSITORY/releases/latest" true)
        if [ "$latest" != null ]; then
            json_field id <<< "$latest" >/dev/null
            GITHUB_VERSION=$(policy normalize --version "$(json_field tag_name <<< "$latest")" | json_field version)
        fi
    fi
    DECISION=$(policy decide --version "$VERSION" --main-revision "$MAIN_REVISION" \
        --latest-version "$DOCKER_VERSION" --github-latest-version "$GITHUB_VERSION")
}
PHASE="$OPERATION"
case "$OPERATION" in
    prepare)
        if [ "${EVENT_NAME:-}" = workflow_dispatch ]; then
            [ "${EVENT_REF:-}" = refs/heads/main ]
            VERSION="${INPUT_VERSION:-}"
        else
            [ "${EVENT_NAME:-}" = push ] && [[ "${EVENT_REF:-}" == refs/tags/* ]]
            VERSION="${EVENT_REF#refs/tags/}"
        fi
        TARGET=$(policy normalize --version "$VERSION")
        VERSION=$(json_field version <<< "$TARGET")
        TAG=$(json_field tag <<< "$TARGET")
        [[ "${CONTROL_SHA:-}" =~ ^[0-9a-f]{40}$ ]]
        git_cmd fetch --no-tags origin +refs/heads/main:refs/remotes/origin/main >/dev/null
        git_cmd fetch --no-tags origin "refs/tags/$TAG" >/dev/null
        SOURCE_SHA=$(git_cmd rev-parse 'FETCH_HEAD^{commit}')
        if [ "$EVENT_NAME" = push ]; then
            [[ "${EVENT_SHA:-}" =~ ^[0-9a-f]{40}$ ]]
            EVENT_COMMIT=$(git_cmd rev-parse --verify "${EVENT_SHA}^{commit}")
            if [ "$EVENT_COMMIT" != "$SOURCE_SHA" ]; then
                echo '远端 Tag 与触发推送的提交不一致，停止发布。' >&2
                exit 1
            fi
        fi
        git_cmd merge-base --is-ancestor "$SOURCE_SHA" refs/remotes/origin/main
        check_tag
        printf '{"version":"%s","tag":"%s","source_sha":"%s","control_sha":"%s"}\n' "$VERSION" "$TAG" "$SOURCE_SHA" "$CONTROL_SHA"
        ;;
    check-tag) check_tag; printf '{"tag_verified":true}\n';;
    export-source)
        # 仅取固定提交的数据；宿主不检出、不运行候选工作树或 Git hooks。
        check_tag
        git_cmd fetch --no-tags origin "$SOURCE_SHA" >/dev/null
        [ "$(git_cmd rev-parse 'FETCH_HEAD^{commit}')" = "$SOURCE_SHA" ]
        git_cmd archive --format=tar "$SOURCE_SHA" > "$WORK/source.tar"
        python3 "$SCRIPT_DIR/release_files.py" extract "$WORK/source.tar" "$OUTPUT"
        ;;
    set-revision)
        policy normalize --version "$VERSION" >/dev/null
        pom_xml set "$REPO/pom.xml" "$VERSION"
        ;;
    release-status)
        TAG=$(policy normalize --version "$VERSION" | json_field tag)
        LATEST=$(github_api "repos/$GITHUB_REPOSITORY/releases/latest" true)
        if [ "$LATEST" = null ]; then printf '{"make_latest":false}\n'
        else
            json_field id <<< "$LATEST" >/dev/null
            CURRENT_TAG=$(json_field tag_name <<< "$LATEST")
            policy normalize --version "$CURRENT_TAG" >/dev/null
            if [ "$CURRENT_TAG" = "$TAG" ]; then printf '{"make_latest":true}\n'
            else printf '{"make_latest":false}\n'; fi
        fi
        ;;
    notes)
        : > "$OUTPUT"
        VERSION=$(policy normalize --version "$VERSION" | json_field version)
        CHANGELOG="$REPO/CHANGELOG.md"
        if [ -n "$SOURCE_SHA" ]; then
            [[ "$SOURCE_SHA" =~ ^[0-9a-f]{40}$ ]]
            CHANGELOG="$WORK/CHANGELOG.md"
            ENTRIES=$(git_cmd ls-tree "$SOURCE_SHA" -- CHANGELOG.md)
            if [ -n "$ENTRIES" ]; then
                git_cmd show "$SOURCE_SHA:CHANGELOG.md" > "$CHANGELOG"
            fi
        fi
        if [ -f "$CHANGELOG" ]; then
            awk -v v="$VERSION" '
              /^## / {if(active)exit; plain="## "v; tail=substr($0,length(plain)+1,1);
                active=(index($0,"## ["v"]")==1 || (index($0,plain)==1 && (tail=="" || tail==" ")))}
              active {print}
            ' "$CHANGELOG" > "$OUTPUT"
        fi
        if [ ! -s "$OUTPUT" ]; then printf 'Release %s\n\nSee CHANGELOG.md for details.\n' "$VERSION" > "$OUTPUT"; fi
        ;;
    promote)
        VERSION=$(policy normalize --version "$VERSION" | json_field version)
        [[ "$IMAGE" =~ ^ghcr\.io/[a-z0-9_.-]+/[a-z0-9_.-]+$ ]]
        if [ "$SKIP_DOCKER" = false ]; then policy validate-digest --digest "$DIGEST" >/dev/null; fi
        PHASE=check-tag; check_tag
        if [ "$SKIP_DOCKER" = false ]; then
            PHASE=check-version-digest
            CURRENT_DIGEST=$(docker buildx imagetools inspect "$IMAGE:$VERSION" --format '{{.Manifest.Digest}}')
            if [ "$CURRENT_DIGEST" != "$DIGEST" ]; then
                echo '版本镜像已变更。请核对该版本最近一次成功推送的运行和 digest。' >&2
                exit 1
            fi
        fi
        PHASE=read-state; read_state; log decision
        if [ "$(json_field update_main <<< "$DECISION")" = true ]; then
            PHASE=prepare-main
            NEXT=$(json_field next_revision <<< "$DECISION")
            git_cmd checkout --detach "$MAIN_SHA" >/dev/null
            pom_xml set "$REPO/pom.xml" "$NEXT"
            git_cmd add -- pom.xml
            git_cmd -c 'user.name=GitHub Action' -c user.email=action@github.com commit \
                -m 'chore(release): 推进下一开发版本' -m "- 更新根 POM revision 至 $NEXT" >/dev/null
            PHASE=check-tag-before-main; check_tag
            PHASE=push-main; git_cmd push origin HEAD:refs/heads/main >/dev/null; log push-main-completed
        else log main-unchanged; fi
        if [ "$SKIP_DOCKER" = true ]; then log latest-skipped; exit 0; fi
        for target in docker github; do
            PHASE="check-tag-before-$target"; check_tag
            PHASE="read-state-before-$target"; read_state
            if [ "$(json_field promote_latest <<< "$DECISION")" != true ]; then log promotion-stopped; exit 0; fi
            PHASE="promote-$target"
            if [ "$target" = docker ]; then
                if [ "$LATEST_DIGEST" != "$DIGEST" ]; then
                    docker buildx imagetools create --tag "$IMAGE:latest" "$IMAGE@$DIGEST" >"$WORK/docker-output" 2>"$WORK/docker-error"
                fi
            else
                TAG=$(policy normalize --version "$VERSION" | json_field tag)
                RELEASE=$(github_api "repos/$GITHUB_REPOSITORY/releases/tags/$TAG" false)
                LATEST=$(github_api "repos/$GITHUB_REPOSITORY/releases/latest" true)
                ID=$(json_field id <<< "$RELEASE")
                LATEST_ID=''
                if [ "$LATEST" != null ]; then LATEST_ID=$(json_field id <<< "$LATEST"); fi
                if [ "$LATEST_ID" != "$ID" ]; then
                    github_api "repos/$GITHUB_REPOSITORY/releases/$ID" false --method PATCH -f make_latest=true >/dev/null
                fi
            fi
            log "promote-$target-completed"
        done
        ;;
    *) echo '未知发布阶段。' >&2; exit 2;;
esac
