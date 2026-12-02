# syntax=docker/dockerfile:1
# ============================================
# Dockerfile
# 多阶段构建，支持本地和 CI/CD 环境
# 使用 BuildKit 缓存挂载加速依赖下载
# ============================================

# -------------------- 构建阶段 --------------------
FROM maven:3.9-eclipse-temurin-17 AS builder

WORKDIR /build

# 复制 pom 文件（利用 Docker 缓存层）
COPY pom.xml .
COPY start/pom.xml start/
COPY client/pom.xml client/
COPY adapter/pom.xml adapter/
COPY app/pom.xml app/
COPY domain/pom.xml domain/
COPY infrastructure/pom.xml infrastructure/

# 下载依赖（使用 BuildKit 缓存挂载，加速后续构建）
RUN --mount=type=secret,id=maven_settings,required=true \
    --mount=type=cache,id=midgard-maven-secret-v1,target=/root/.m2/repository \
    mvn -s /run/secrets/maven_settings dependency:go-offline -B -DskipTests

# 复制源代码
COPY . .

# 先修复代码格式（解决 Windows CRLF 换行符问题）
RUN --mount=type=secret,id=maven_settings,required=true \
    --mount=type=cache,id=midgard-maven-secret-v1,target=/root/.m2/repository \
    mvn -s /run/secrets/maven_settings spotless:apply -B

# 构建项目（使用缓存挂载）
RUN --mount=type=secret,id=maven_settings,required=true \
    --mount=type=cache,id=midgard-maven-secret-v1,target=/root/.m2/repository \
    mvn -s /run/secrets/maven_settings clean package -DskipTests -Pci

# -------------------- 运行阶段 --------------------
FROM eclipse-temurin:17-jre AS runtime-base

LABEL maintainer="YoungerYang-Y"
LABEL description="Midgard Backend Template"

# 安装运行时依赖，并创建非 root 用户
RUN apt-get update && \
    apt-get install -y --no-install-recommends wget && \
    rm -rf /var/lib/apt/lists/* && \
    groupadd --system app && \
    useradd --system --gid app --create-home --home-dir /app app

WORKDIR /app

# 设置文件权限
RUN chown -R app:app /app
USER app

# 暴露端口
EXPOSE 8081

# JVM 优化参数
ENV JAVA_OPTS="-Xms128m -Xmx256m -XX:+UseSerialGC -XX:MaxRAM=512m"

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD wget -q --spider http://localhost:8081/actuator/health || exit 1

# 启动命令
ENTRYPOINT ["sh", "-c", "java $JAVA_OPTS -jar app.jar"]

# 发布只组装同次运行通过门禁的 JAR，写权限 job 不运行候选 Maven。
FROM runtime-base AS release
COPY --chown=app:app app.jar app.jar

# 默认本地构建仍使用完整的 Maven 多阶段入口。
FROM runtime-base AS runtime
COPY --from=builder --chown=app:app /build/start/target/start-*-exec.jar app.jar
