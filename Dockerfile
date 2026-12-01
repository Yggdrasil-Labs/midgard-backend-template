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
FROM eclipse-temurin:17-jre

LABEL maintainer="YoungerYang-Y"
LABEL description="Midgard Backend Template"

# 安装运行时依赖，并创建非 root 用户
RUN apt-get update && \
    apt-get install -y --no-install-recommends wget && \
    rm -rf /var/lib/apt/lists/* && \
    groupadd --system app && \
    useradd --system --gid app --create-home --home-dir /app app

WORKDIR /app

# 从构建阶段复制 Spring Boot 可执行 fat JAR（-exec classifier，见 start/pom.xml）
COPY --from=builder /build/start/target/start-*-exec.jar app.jar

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
