# midgard-backend-template

> 遵循 COLA 分层理念的 DDD 后端服务模板，用于快速启动符合分层边界的 Spring Boot 微服务。

## 技术栈

- Java 17 + Spring Boot 3.3
- COLA 理念的 DDD 分层架构（adapter → app → domain ← infrastructure）
- MySQL 8.4 + MyBatis-Plus（`@AutoMybatis` 自动生成 Mapper）
- MapStruct 对象转换
- Flyway 迁移、Customer REST API、springdoc OpenAPI 和 Actuator 健康检查

## 快速开始

准备 Java 17 和可连接的 MySQL，创建本地开发数据库。从仓库根目录把配置示例复制到外部配置目录，再填写本地数据库连接信息。已有本地配置可直接放到同一位置。

```bash
mkdir -p config
cp -n start/src/main/resources/application-local.yml.example config/application-local.yml
```

打包并启动服务。Start 模块从 classpath 加载 Flyway 迁移，启动需要可连接的 MySQL；启动后可访问 `http://localhost:8081/actuator/health` 和 `http://localhost:8081/swagger-ui.html`。该步骤是使用模板的部署/运行流程，不是模板版本发布的前置条件。

```bash
./mvnw -B -ntp -pl start -am clean package -DskipTests
java -jar start/target/start-*-exec.jar --spring.config.additional-location=file:./config/
```

## 开发命令

```bash
./mvnw -B -ntp test
./mvnw -B -ntp -Pprecheck clean verify
./mvnw -B -ntp -Pci clean verify
```

环境、命令的实际验证范围和交付纪律见[开发指南](docs/engineering/development.md)。

运行日志使用 Mimir 控制台文本预设；默认激活 local，仅 local/dev 且未混入 test/prod 时开启开发 CORS，默认来源为 `http://localhost:5173`。切换端口或主机需配置明确来源；实际使用方式与追踪边界见[运行时配置](docs/engineering/development.md#运行时配置)。

## 模块结构

| 模块 | 角色 |
|------|------|
| `client` | 外部契约预留层（当前仅有包结构，尚无跨服务接口与 DTO） |
| `adapter` | 协议适配层（当前已有 Customer HTTP 接口，其他协议按需扩展） |
| `app` | 应用层（用例编排、事务边界） |
| `domain` | 领域层（业务规则、Repository 接口） |
| `infrastructure` | 基础设施层（持久化实现、外部 Gateway） |
| `start` | 启动层（Spring Boot 启动与装配） |

详细的分层职责、依赖方向、包结构与命名约束见 [`ARCHITECTURE.md`](./ARCHITECTURE.md)。

## 常见问题

<details>
<summary><b>Q: 为什么没有 Mapper 接口文件？</b></summary>

使用 `@AutoMybatis` 注解在编译期自动生成：

```java
@TableName("customer")
@AutoMybatis
public class CustomerDO { }
```
</details>

<details>
<summary><b>Q: Entity 与 DO 的区别？</b></summary>

- **Entity**：包含业务逻辑和行为方法（Domain 层）
- **DO**：只包含数据字段，对应数据库表（Infrastructure 层）

两者通过 `InfraConvertor` 转换。
</details>

<details>
<summary><b>Q: Convertor 与 Assembler 的区别？</b></summary>

- **Convertor**：Cmd → Entity（写入方向）
- **Assembler**：Entity → CO（读取方向）
</details>

## 使用模板

```bash
# 全局替换包名
io.yggdrasil.labs.midgard → io.your.company.yourservice

# 修改项目名
pom.xml: midgard-backend-template → your-service-name
```

## 容器构建

在仓库根目录运行以下命令。将 `../settings.xml` 替换为构建上下文之外的 Maven 配置文件路径，按需在该文件中配置仓库认证和代理。Docker BuildKit 通过 `maven_settings` secret 将文件挂载到构建阶段。

```sh
docker build --secret "id=maven_settings,src=../settings.xml" -t my-service:local .
```

历史版本重发须从已升级的 main 手动调用 Release，发布中断后的操作见[故障恢复](.github/Workflow.md#4-处理发布故障)。本地单测不证明镜像层/缓存无泄漏或远端发布成功；这些需专用Docker环境与获准的fork演练。

CI 负责源码与质量门禁；Release 负责固定候选、构建并发布版本制品/镜像。模板版本发布不要求连接生产 MySQL、Flyway 实迁或配置生产域名。使用模板部署服务时，目标环境的数据库迁移、应用启动、HTTP 联调与域名配置须单独验收；当前 1.3.0 Customer 契约与升级步骤见[API 契约](docs/design-docs/arch-api-contract.md#影响范围与兼容性)。

## 提交规范

Conventional Commits：`<type>(<scope>): <中文描述>`

## 相关文档

- 架构与分层约束：[`ARCHITECTURE.md`](./ARCHITECTURE.md)
- 文档总索引：[docs/index.md](docs/index.md)
- AI Agent 导航：[`AGENTS.md`](./AGENTS.md)
- 开发与协作：[开发指南](docs/engineering/development.md)
