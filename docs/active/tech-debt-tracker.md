---
updated: 2026-12-12
---

# Tech Debt Tracker

本文件记录已核实的工程欠账、待验证风险及关闭依据。保留原有 ID，按当前事实更新状态；登记不代表已经立项或修复。

## 2026-10-24 复核基线与证据边界

- 复核基线：`c7043d2`，Java 17、Mimir Parent/BOM 2.3.0；覆盖当前后端源码、构建发布配置、文档与测试源码，跨项目仅核对 Asgard 错误消费契约及 Bifrost 的 Customer 样例。
- 本轮实际检查：源码与配置对照、默认/ci/precheck 有效 POM 核对、DDL 副本比对、文档路径与引用检查。没有执行 HTTP、数据库并发、Docker 构建或真实发布验证，也没有查询本轮远端 CI 结果。
- 既有验证：本次会话此前在 WSL / Java 17.0.19 / Maven 3.9.16 执行 `./mvnw -B -ntp clean verify -DskipITs` 成功，29 项单测及架构测试通过。容器集成测试未执行；日志明确跳过 JaCoCo 与 Spotless check，因此该结果不能证明覆盖率或格式门禁通过。
- 2026-09-22 在 `83423ca` 上登记的 TD-005～TD-010 已逐项重核；旧环境运行结果只作为历史证据。此前提出的进一步依赖升级未被采纳，本轮不将其列入实施队列。

## 状态总览

当前 **7 项开放（5 项 P1、2 项 P2）、1 项待验证、1 项待评估、6 项关闭**。没有证据充分的 P0 事项。

- **P1**：存在明确功能缺口、数据一致性或构建发布风险，优先处理。
- **P2**：主要增加维护成本或削弱防回归保障，可排在 P1 之后。
- **待验证**：静态风险明确，但实际行为仍缺运行证据，不按已复现缺陷计数。

| ID | 优先级 | 状态 | 主题 | 处理边界 |
| --- | --- | --- | --- | --- |
| TD-007 | P1 | 开放 | 构建凭据写入 builder 层及缓存风险 | Dockerfile / Release |
| TD-008 | P1 | 开放 | 旧版本重发可能倒退 main 版本及 latest 镜像 | Release |
| TD-005 | P1 | 开放 | 并发更新可能假成功或覆盖其他修改 | App / Repository / 数据库 |
| TD-009 | P1 | 开放（后端已实现，待跨项目验收） | 前后端错误响应契约不一致 | Midgard / Asgard 协同 |
| TD-010 | P1 | 开放 | 输入长度与数据库约束不一致 | 请求 / 应用与领域入口 / 持久化 |
| TD-012 | P2 | 开放（副本已清理，待验收） | 数据库迁移脚本有两份手工副本 | 数据库迁移 / 构建 |
| TD-014 | P2 | 开放（本地已实现，待运行验收） | 运行时配置与组件未收敛到 Mimir | 日志 / CORS / COLA 组件 / Bean 装配 |
| TD-011 | 待定 | 待验证 | Mimir 异常处理器装配与实际响应未核验 | Adapter / Mimir Exception Starter |
| TD-015 | 待定 | 待评估 | CO/Cmd/Qry 的契约归属 | App / Client |

## 优先处理项

### TD-007：构建凭据写入 builder 层及缓存风险

**历史证据与影响**：加固前的 Dockerfile 通过 `ARG GITHUB_TOKEN` 将认证信息写入普通构建层的 `/root/.m2/settings.xml`；当时的本地构建脚本与 Release 均沿用 build arg，Release 还导出 `cache-to: type=gha,mode=max`。认证材料可能随 builder 层和缓存留存。

**下一步与关闭条件**：本地构建与 Release 已改用 BuildKit secret mount。用专用测试标记验证日志、构建层、导出缓存及最终镜像均不包含标记，且依赖解析成功。

**证据边界**：本轮仅核对源码，未证实实际泄露；最终运行阶段只复制 JAR，不能推断最终运行镜像必然包含 Token。

**实施归属**：[1.3.0 release-hardening](1.3.0/release-hardening/plan.md) 已完成本地 Maven settings secret、上下文与缓存隔离及脚本回归；真实认证/层与缓存标记验收未执行，本条保持开放，实际交付统一见[版本记录](1.3.0/release.md)。

### TD-008：旧版本重发可能倒退 main 版本及 latest 镜像

**加固前的行为**：旧发布流程根据所选 tag 的 patch + 1 回写 main 的 `revision`，无条件生成 Docker `latest`，跨版本运行会争用共享状态。

在旧流程中，例如 main 已为 `1.4.0-SNAPSHOT`，重发 `1.2.0` 会尝试写入 `1.2.1-SNAPSHOT`，并可能将 `latest` 指向旧镜像。实际执行还受权限及分支保护影响，本轮未触发发布。

**下一步与关闭条件**：隔离旧版重发与当前版本推进，对 main 及 latest 增加版本单调性、条件更新和并发协调。验证最新发布、旧 tag 重发、重复执行及并行发布；旧版重发不改 main/latest，重复执行不产生多余版本提交。

**实施归属**：[1.3.0 release-hardening](1.3.0/release-hardening/plan.md) 已完成本地正式版本校验、跨版本串行、幂等恢复与安全共享状态推进；历史 tag 从升级后的 main 手动入口重发。纯策略与CLI进程替身通过，真实fork发布演练未执行，本条保持开放，实际结果见[版本记录](1.3.0/release.md#release-hardening2026-12-01)。

### TD-005：并发更新可能假成功或覆盖其他修改

**原问题与影响**：[CustomerAppServiceImpl](../../app/src/main/java/io/yggdrasil/labs/midgard/app/customer/application/CustomerAppServiceImpl.java) 先读取实体，再修改字段并返回成功对象；[CustomerRepositoryImpl](../../infrastructure/src/main/java/io/yggdrasil/labs/midgard/infrastructure/persistence/impl/CustomerRepositoryImpl.java) 将完整实体转 DO 后调用 `updateById`，忽略影响行数，[CustomerDO](../../infrastructure/src/main/java/io/yggdrasil/labs/midgard/infrastructure/persistence/dataobject/CustomerDO.java) 无版本字段。

读取后被其他事务删除时，更新 0 行仍可能返回成功；两个请求基于旧实体修改不同字段时，也可能覆盖另一请求的修改。现有单测未证明真实数据库的并发行为，后续按需人工运行验证，不新增集成测试。

**下一步与关闭条件**：明确并发写入语义，检查影响行数，采用版本条件更新等策略。用真实 MySQL 和事务屏障稳定覆盖“读后被删”及两个并发更新，证明无假成功、无静默覆盖，同时保留正常更新行为。

**实施进展（2026-11-27）**：[data-consistency](1.3.0/data-consistency/plan.md) 已增加版本模型、V2 迁移和影响行数检查；更新零行通过同事务 FOR UPDATE 当前读区分 20001/21002，并补仓储回归与真实 Mapper SQL 生成单元测试。整体本地门禁结果集中见[版本记录](1.3.0/release.md)，不在本条重复维护测试计数。

**证据边界**：SQL 生成及隔离单元测试不证明数据库运行的并发行为；真实 MySQL 受控交错仍待验收，本条保持开放。不额外把可成立的幂等删除语义登记为缺陷。

### TD-009：前后端错误响应契约不一致

**原问题与影响**：历史本地 ErrorResponse/GlobalExceptionHandler 使用 code/message，而 [Asgard 拦截器](../../../asgard-frontend-template/src/utils/api/request.ts) 的非 2xx 分支读取 errCode/errMessage，业务码及字段说明可能丢失。

**后端进展（2026-11-21）**：[error-contract-r](1.3.0/error-contract-r/plan.md) 已将五接口统一为 Mimir R，移除本地 Advice/ErrorResponse，业务异常为 HTTP 200 + 业务码、MVC 校验为 HTTP 400；70 个 standalone/序列化/追踪场景及包含 Mockito 套件的完整本地门禁已通过（209 项测试）。前端未改、真实消费链路未验证，不能关闭本条。

历史 `CustomerApiIT` 曾断言 `$.code`，不能证明前端能正确消费；该测试已按用户要求移除。与 [Asgard 错误契约债](../../../asgard-frontend-template/docs/active/tech-debt-tracker.md#api-contract-r) 对应同一跨项目问题。

**下一步与关闭条件**：以当前 `R` 契约为准，用后端真实序列化结果驱动前端消费测试，覆盖成功、HTTP 200 + 20001/21001、400 校验、404 协议及 500 系统错误，并完成至少一次真实 HTTP/消费者链路验证。与 TD-011 一起核对实际启用的异常处理器，避免只验证隔离响应来源。

**跨仓复核（2026-12-12）**：版本 PR #55 中的 MockMvc 响应经时间戳归一化后，16 份样例与 Asgard 一致。实际 HTTP 与消费者联调仍待验收。

### TD-010：输入长度与数据库约束不一致

**原问题**：创建/更新请求与 Domain 曾未限制邮箱、电话长度，而[迁移 DDL](../../start/src/main/resources/db/migration/V1__create_customer.sql) 上限分别为 100 和 20。该输入错误路径缺口曾由 P2 调整为 P1。

**当前进展（2026-11-21）**：请求 DTO/Cmd/Domain 已补齐 50/100/20 约束；HTTP 非法字段和空更新在进入 App 前拒绝，直接调用仍有领域防线。Domain、请求校验及 App/Infrastructure Mockito 回归均已通过完整本地门禁；真实应用/数据库运行证据未补充，保持开放，不将隔离测试等同实际环境验收。

**剩余验收与关闭条件**：请求 DTO、Cmd、Domain 已有 50/100/20 长度约束；源码/隔离测试证据不等同真实运行验收。专用环境验证 email 100/101、phone 20/21 及电话缺省；超长输入返回 400 和明确字段说明，拒绝后数据库不变。此验证不要求模板版本发布前连接生产数据库。

## 维护与防回归项

### TD-001：文档事实漂移且缺少一致性检查

README 已按 Start POM 和应用配置核准 Customer 模板的能力。CI 与本地通过 [check-docs.py](../../scripts/check-docs.py) 检查当前文档链接、片段、索引可达性及需求登记；断链、错锚点和未登记需求在本地验证中均返回失败。已按本地证据关闭，远端 CI 待运行。

### TD-002：数据库结构参考文档缺失

[结构参考](../generated/db-schema.md) 由 [export-db-schema.py](../../scripts/export-db-schema.py) 按顺序读取唯一 Flyway SQL 源生成。覆盖 V2 后 Customer 的字段、默认值、主键和索引。CI 以 `--check` 检查漂移，已按文档交付范围关闭。TD-012 的实际迁移验收单独跟踪。

### TD-012：数据库迁移脚本有两份手工副本

**原问题与进展**：根目录曾保留与 [Start 模块 V1](../../start/src/main/resources/db/migration/V1__create_customer.sql) 相同的手工副本，而实际 Flyway 配置只读取 `classpath:db/migration`，存在两处维护导致分叉的风险。2026-11-07 已按确认的方案删除根目录副本及旧说明，唯一迁移源保留在 Start 模块；维护规则统一进入[开发指南](../engineering/development.md#数据库迁移)，应用与测试的加载配置保持原样。

**验证与关闭边界**：清理前两份 V1 内容哈希一致，保留脚本的内容与文件名不变。本地构建、29 项单元及架构测试、文档引用检查通过；普通 JAR 和可执行 JAR 均只包含一份 V1，其内容与保留源文件一致。尚未执行真实数据库迁移新增验收，仍需确认实际迁移及 Flyway 校验行为；验收前保持开放。

**后续迁移（2026-11-27）**：[data-consistency](1.3.0/data-consistency/plan.md) 新增唯一源内的 V2，并明确 V1 结构前置比对、空库 V1+V2 与旧库升级的人工验收；V1 内容不改。新迁移脚本与打包检查不能代替真实 MySQL/Flyway 验收，本条仍保持开放。

### TD-013：架构测试未覆盖部分已声明边界

**接入推荐规则前的缺口**：[ARCHITECTURE](../../ARCHITECTURE.md) 明确禁止 Domain 依赖 client 或数据库映射；[ArchitectureTest](../../start/src/test/java/io/yggdrasil/labs/midgard/start/ArchitectureTest.java) 仅定义 Start、Adapter、App、Domain、Infrastructure 五层，未将 Client 作为被约束目标，也没有校验 Domain 的持久化注解或框架依赖。当时的层间测试因此无法完整执行这些约束。

**原关闭条件**：为已声明但未覆盖的边界增加针对性规则；用最小违规夹具分别证明 Domain→Client 和持久化映射注解能被拒绝，同时当前合法代码仍通过。此项描述的是防回归缺口，不代表当前 Domain 已存在违规。

**实施与关闭（2026-11-30）**：[1.3.0 arch-test-adoption](1.3.0/arch-test-adoption/plan.md) 已接入 Mimir 推荐组合并保留原 Start/五层保护。Domain→Client、真实持久化注解负例已取得 Red/Green，合法控制组、实际生产扫描及其他隔离回归通过；完整本地 precheck/ci 门禁、独立代码审查与制品隔离检查通过，满足本条关闭条件，状态为已关闭。实际命令、计数与环境集中见[版本记录](1.3.0/release.md#arch-test-adoption2026-11-30)。本批随本次提交交付，未推送，远端 CI 未验证；此项只证明架构防回归，不证明完整应用或数据库运行行为。

### TD-014：运行时配置与组件未收敛到 Mimir

**原问题（2026-11-27，基线 5246d96）**：Start 已依赖 Mimir Log/Web 2.4.0，但原 `start/src/main/resources/logback-spring.xml` 使用本地 `%msg` 控制台格式，原 Adapter `web/CorsConfig.java` 在所有 profile 声明 localhost 任意端口；四项 COLA 组件及根 BOM、Application 包扫描仍保留，application.yml 允许 Bean 覆盖。该基线的业务源码已无 COLA 类型使用，Client 三处 package-info 仍指导继承其 DTO 基类。

**影响与方案**：重复配置掩盖框架能力与装配边界，未显式区分开发跨域环境；这不证明实际泄露或 Bean 冲突已发生。已建立 [1.3.0 mimir-runtime-adoption](1.3.0/mimir-runtime-adoption/plan.md) 方案，采用显式 container/text 日志、明确来源的开发 CORS、组件清理及覆盖关闭；实际实施与验证进度集中见[版本记录](1.3.0/release.md)，不以方案就绪代替运行证据。

**本地进展（2026-11-28）**：组件与包扫描已清理，本地 XML/CORS 已移除；显式 container/text、精确来源 CORS、Bean 覆盖关闭已配置。隔离回归、完整门禁、依赖树/JAR 和独立代码审查已通过，计数与命令集中见版本记录；实际启动/日志/CORS/追踪/浏览器运行证据仍待补，本条保持开放。

**关闭条件**：实际依赖树/JAR 无 COLA 组件，重复本地 XML/CORS 已清理；本地隔离回归与质量门禁通过，并取得专用环境的启动无覆盖、日志输出/脱敏、访问记录、profile CORS 与客户响应追踪证据。终态 access traceId 受框架时序限制，不将其完整关联列为本项保证；具体范围见设计。远端 CI 与前端消费状态单列，未取得运行证据时保留开放。

## 待验证项

### TD-011：Mimir 异常处理器装配与实际响应未核验

**当前实现**：本地 `GlobalExceptionHandler`/`ErrorResponse` 已删除，API 契约由 Mimir `MimirExceptionHandler` 提供；standalone 测试已核对绑定、字段错误和系统异常映射。完整应用中的 Handler 自动装配、异常匹配顺序与真实 HTTP 响应仍缺运行证据。

**下一步与关闭条件**：在专用运行环境核验实际启用的 Mimir Handler，并采集绑定/校验、业务异常及系统异常响应，确认状态码、`R` 信封、traceId 和安全消息符合[API 契约](../design-docs/arch-api-contract.md)。不新增集成测试；模板版本发布不依赖生产部署或生产域名。

### TD-015：CO/Cmd/Qry 的契约归属

Customer 的命令、查询和视图目前由 App 维护，Client 只保留包声明。1.3.0 沿用该归属。出现实际跨服务消费者时，再评估哪些字段构成对外契约、是否需要迁入 Client，以及调用方的兼容成本。当前层级见[领域说明](../DOMAINS.md#各层实现状态)。

## 已关闭项

| ID | 关闭日期 | 主题 | 关闭依据与边界 |
| --- | --- | --- | --- |
| TD-001 | 2026-12-01 | 文档事实漂移且缺少一致性检查 | [文档一致性](1.3.0/release.md#docs-consistency2026-12-01)已核对现行说明，CI 已接入本地验证过的检查入口。 |
| TD-002 | 2026-12-01 | 数据库结构参考文档缺失 | [结构参考](../generated/db-schema.md)可离线重建并检查。 |
| TD-003 | 2026-10-23 | 模板业务示例不足 | 当时 Customer 已具备 Domain/App/Infrastructure/Adapter 完整链路，历史 CustomerApiIT 提供 CRUD 样例；该集成测试现已按用户要求移除，Bifrost 示例不在本次清理范围。保留原关闭事实，不代表运行验收通过。 |
| TD-004 | 2026-06-07 | 前端相关文档仍为占位 | 沿用原关闭日期；本轮确认 FRONTEND.md 已不存在。 |
| TD-013 | 2026-11-30 | 架构测试未覆盖部分已声明边界 | 推荐组合、原 Start 保护、违规夹具与合法生产扫描通过；完整本地门禁及独立审查通过，详见[版本记录](1.3.0/release.md#arch-test-adoption2026-11-30)。本批远端 CI 未验证，不延伸至运行环境验收。 |

### TD-006：质量门禁入口与签名职责混杂

**2026-12-12 关闭**。按[升级门禁方案](1.3.0/mimir-upgrade-gates/plan.md)统一为 Mimir 2.4.0 的 `-Pci clean verify`，保留 PMD/CPD 阻断，签名与普通检查分离。移除集成测试后已复验无需跳过参数。[main 5b61b61 的 CI](https://github.com/Yggdrasil-Labs/midgard-backend-template/actions/runs/48796908717) 通过，322 项测试全部执行，无跳过。该结论仅覆盖构建门禁。

## 建议处理顺序

1. TD-007、TD-008 按发布计划在专用环境核验。
2. TD-005、TD-009、TD-010、TD-011、TD-012、TD-014 按各条目的运行或消费边界核验；模板测试继续使用单元、standalone 与架构测试。
3. TD-015 留待出现跨服务消费者时评估。

## 复核与关闭规则

- 每次关闭保留日期、代码或验证证据；“配置已声明”“测试已存在”“命令已执行”和“实际通过”分开记录。
- 修复进入执行计划后再挂对应链接；当前条目均未因此自动立项。
- 源码静态结论不写成线上事故、实际泄露或运行复现；未知项必须有下一步核验方式。
