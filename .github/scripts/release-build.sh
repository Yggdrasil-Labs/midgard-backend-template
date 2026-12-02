#!/usr/bin/env bash
# 候选 Maven 只在隔离容器运行；不挂载宿主 home、Git、Docker socket 或 Actions 端点。
set -Eeuo pipefail
SOURCE_DIR=$(cd -- "${1:?源码目录缺失}" && pwd -P)
SETTINGS_FILE=${2:?Maven settings 缺失}
: "${RELEASE_VERSION:?}" "${SOURCE_SHA:?}" "${EVENT_NAME:?}"
[[ "$SOURCE_DIR" != *:* && "$SETTINGS_FILE" == /* && "$SETTINGS_FILE" != *:* ]]
[[ -w "$SOURCE_DIR" && -f "$SETTINGS_FILE" && ! -L "$SETTINGS_FILE" ]]
CONTAINER="midgard-release-$(python3 -c 'import uuid; print(uuid.uuid4().hex)')"
COMMAND_TOKEN=$(python3 -c 'import uuid; print(uuid.uuid4().hex)')
cleanup() {
    docker rm --force "$CONTAINER" >/dev/null 2>&1 || true
    printf '::%s::\n' "$COMMAND_TOKEN"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
# 候选 stdout 不得发送工作流命令；恢复用的随机值不传入容器。
printf '::stop-commands::%s\n' "$COMMAND_TOKEN"
docker run --rm --name "$CONTAINER" --read-only --cap-drop ALL \
    --security-opt no-new-privileges --user "$(id -u):$(id -g)" \
    --tmpfs /tmp:rw,exec,nosuid,nodev,size=4g \
    --volume "$SOURCE_DIR:/build:rw" \
    --volume "$SETTINGS_FILE:/run/secrets/maven_settings:ro" \
    --workdir /build --entrypoint /bin/bash \
    --env HOME=/tmp/midgard-home \
    --env MAVEN_USER_HOME=/tmp/midgard-maven \
    --env 'MAVEN_OPTS=-Xmx1024m -XX:+UseG1GC -Duser.home=/tmp/midgard-home' \
    --env "EVENT_NAME=$EVENT_NAME" --env "RELEASE_VERSION=$RELEASE_VERSION" --env "SOURCE_SHA=$SOURCE_SHA" \
    maven:3.9-eclipse-temurin-17 -euo pipefail -c '
      mkdir -p /tmp/midgard-home
      chmod +x ./mvnw
      maven=(./mvnw -s /run/secrets/maven_settings -B -ntp -U "-Drevision=$RELEASE_VERSION")
      # 仅原始提交的三个历史恢复版本使用迁移前门禁。
      case "$EVENT_NAME:$RELEASE_VERSION:$SOURCE_SHA" in
        workflow_dispatch:1.0.0:357149a4f464386861dd0d23cc96c57fce7465af|\
        workflow_dispatch:1.1.0:4627defed58b983771106101ed8da56dfc755f91|\
        workflow_dispatch:1.2.0:7492f84070047084b7cecd63485d1ec3c05f9506)
          "${maven[@]}" spotless:check clean flatten:flatten package -DskipTests ;;
        *) "${maven[@]}" -Pci clean verify ;;
      esac
    '
