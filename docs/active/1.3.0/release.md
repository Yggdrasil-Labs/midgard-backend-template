# 1.3.0 版本记录

## 版本摘要

- **版本**：1.3.0
- **状态**：本地收尾验证通过，待远端 CI 和发布。模板发布无需生产数据库或域名。部署环境另验 MySQL/Flyway、启动及 HTTP 消费。容器、缓存和 fork 发布演练仍待验收。
- **目标**：围绕消除技术债提升项目质量（文档、架构、测试、构建脚本、基础能力），以 Mimir Boot 2.4.0 能力替换本地重复实现。
- **前置条件**：Mimir Boot 2.4.0 已正式发布（2026-11-20 已核实 Release、发布流水线及 Central 主要制品可下载）。本版本所有需求以 2.4.0 正式版能力为准；本项目非容器门禁已验证，完整应用与数据库集成仍待验收。
- **跨项目协同**：Asgard 前端同步建立 1.3.0，对接本版本的 API 契约；契约规则见 [HTTP API 响应与错误契约](../../design-docs/arch-api-contract.md)。

## 需求交付

需求目录在编写具体方案时建立；方案就绪不代表已进入实施。

| 需求 | 路径 | 简述 | 关联 TD | 依赖 | 状态 |
| --- | --- | --- | --- | --- | --- |
| mimir-upgrade-gates | [实施方案](mimir-upgrade-gates/plan.md) | 升级 Mimir 2.4.0；采用 parent 的 precheck/ci profile 与 PMD/CPD；项目仅维护单元/架构测试；CI 执行 `-Pci verify` | TD-006 | Mimir 2.4.0（已满足） | 已实现，main 基线 CI 通过，TD-006 已关闭 |
| error-contract-r | [实施计划](error-contract-r/plan.md) | 按 API 契约统一为 Mimir `R`；领域错误码枚举；删除本地 Advice 与 `ErrorResponse`；结构化校验详情；补齐长度校验 | TD-009、TD-010、TD-011 | mimir-upgrade-gates（本地已实现） | 已实现，已本地提交为 56a8716；本地完整门禁通过，运行环境及跨项目证据另计 |
| data-consistency | [需求约定](data-consistency/spec.md) · [设计](data-consistency/design.md) · [实施计划](data-consistency/plan.md) | V2 迁移（`version`、审计字段改为 Mimir 命名）；乐观锁与影响行数检查；`AuditorProvider` 示例；分页单次查询；真实 MySQL 迁移验收 | TD-005、TD-012 | error-contract-r | 已实现，已本地提交为 7ec180b；本地完整门禁与独立代码审查通过，真实数据库/应用验收待补 |
| mimir-runtime-adoption | [需求约定](mimir-runtime-adoption/spec.md) · [设计](mimir-runtime-adoption/design.md) · [实施计划](mimir-runtime-adoption/plan.md) | 显式采用 Mimir 控制台日志预设；移除 COLA 组件与扫描；关闭 Bean 覆盖；开发 CORS 使用明确来源并暴露 `X-Trace-Id` | TD-014 | mimir-upgrade-gates、error-contract-r（本地已满足） | 已实现，已本地提交为 5065183；本地完整门禁与独立代码审查通过，真实运行验收待补 |
| arch-test-adoption | [实施方案](arch-test-adoption/plan.md) | 架构测试接入 `ColaArchRules` 并保留 Start 保护；最小违规夹具证明规则生效 | TD-013 | mimir-upgrade-gates | 已实现，已本地提交 04a9492；本地完整门禁与独立代码审查通过，TD-013 已关闭，本批远端 CI 未验证 |
| release-hardening | [需求约定](release-hardening/spec.md) · [设计](release-hardening/design.md) · [实施计划](release-hardening/plan.md) | 构建凭据改用 BuildKit secret；Release 增加版本单调与并发协调；fork 演练验收 | TD-007、TD-008 | 无 | 本地已实现，单元与静态检查通过；Docker/认证/层与缓存/fork验收待补，TD 保持开放，已本地提交 8f4a044 |
| docs-consistency | [实施计划](docs-consistency/plan.md) | 文档链接与索引检查接入 CI；由迁移生成数据库结构文档；同步技术债清单 | TD-001、TD-002 | data-consistency | 本地与 main 基线 CI 的文档及离线生成检查通过 |

推荐顺序：mimir-upgrade-gates → error-contract-r → data-consistency；mimir-runtime-adoption、arch-test-adoption 在升级后并行（前者的 COLA 依赖清理放在 error-contract-r 之后）；release-hardening 可随时插入；docs-consistency 收尾。

### 各需求的范围与验收要点

**mimir-upgrade-gates**

- 根 POM 删除 `ci` profile 的 `skipTests`、`maven.test.skip`，删除本地 Spotless 插件配置（由 parent 在 `validate` 执行 check，不再 apply）。
- Parent 的 PMD/CPD 在 `precheck`、`ci` 下默认只报告不阻断（`pmd.failOnViolation`、`cpd.failOnViolation` 默认 `false`）。根 POM 须显式设置 `pmd.failOnViolation=true`、`cpd.failOnViolation=true`、`pmd.skipPmdError=false`，否则 PMD 违规不会使构建失败。
- 默认 `test`、`verify` 仅执行单元/架构测试；本项目取消 Parent 的 Failsafe 生命周期绑定。`-Pprecheck clean verify` 为全量预检；CI 对所有 PR 统一执行 `-Pci clean verify`，覆盖单元/架构测试、JaCoCo、Spotless check、生产/测试 PMD/CPD 与 Enforcer，无需 Docker 或 `-DskipITs`。
- 补 Infrastructure 必要单元测试，逐模块核对覆盖率实际检查，避免无执行数据被跳过后误判达标。验收注入失败单测、覆盖率不足、格式、生产/测试 PMD/CPD 违规及禁止依赖，共八类；用户已取消集成测试及其故障夹具验收范围。具体范围见实施方案。

**error-contract-r**

- 按[契约](../../design-docs/arch-api-contract.md)实施：成功统一 200 + `R`；业务错误 200 + 异常码；`CustomerErrorCode`（`21001`、`21002`）；开启结构化校验及显式 null 输出；扁平分页转换为 PageRequest，查询/回包使用同一组纠正值；Controller 显式返回 `R`；对外 DTO 实现 Serializable。
- `name`/`email`/`phone` 长度在请求 DTO、`Customer.validate()`、数据库三处一致（50/100/20）。
- 删除本地 Advice 前，保留对 MySQL idx_email 重复的定向翻译；请求校验 400 与 App/Domain 直调 BizException 200 的边界明确。`21002` 在本项只验映射，version/真实冲突仍归 data-consistency。
- 验收：Controller standalone、Handler 和受管序列化单元测试覆盖五接口、字段/对象错误、分页纠正、空 data、错误码和安全消息；email 100/101、phone 20/21 拒绝时无仓储写入。追踪公开组件用隔离夹具验证，自动装配、数据库与真实响应采集按需人工执行，不新增集成测试。范围与文件见计划。

**data-consistency**

- 新增 `V2__customer_audit_and_version.sql`：`created_at`/`updated_at` 改为 `create_time`/`update_time`，新增 `create_by`、`update_by`、`version`（默认 0）；已发布的 V1 不修改。
- `CustomerDO` 增加 `@Version` 与审计字段自动填充；仓储更新检查影响行数，区分不存在（`20001`）与版本冲突（`21002`）。
- 提供 `AuditorProvider` 示例 Bean（返回 `system`），注释说明接入认证时的替换点；不实现认证。
- 分页改为单次 `selectPage`，使用 mybatis starter 的 `PageConverters.toMybatisPage(PageRequest)` 与 `PageConverters.toPageResult(IPage)`，移除重复 count。
- 验收：在专用 MySQL 环境人工运行 V1→V2 迁移与 Flyway validate（对应 TD-012 待验收部分），通过两会话受控事务交错核验“读后被删”与并发更新，检查影响行数、版本及审计字段；仓储结果分支以单元测试验证，不新增集成测试，不以 mock 结果代替数据库运行证据。

**mimir-runtime-adoption**

- 删除本地 XML 的同时显式选择 Mimir `container.xml` 与 text，保留标准输出、四组凭据脱敏及访问日志；精确配置与 profile 矩阵由[设计](mimir-runtime-adoption/design.md)维护，不能仅删除文件而落回 starter 的旧日志配置。
- 删除本地 CorsConfig，采用 Mimir 明确 Origin 白名单；默认 localhost:5173，仅 local/dev 且没有 test/prod 时开启。原 `/api/**` 范围变为框架固定 `/**`，localhost 任意端口兼容取消；Content-Disposition 保留并新增 X-Trace-Id 暴露。
- 移除 client 的 dto、domain 的 exception/domain-starter、app 的 catchlog-starter 及根 COLA BOM/property；清理扫描和相关基类说明，保留 COLA 分层理念。error-contract-r 已替换异常/DTO 调用，Domain 已依赖 mimir-boot-common，不重复添加。
- 关闭 Bean 覆盖。分别验收请求处理期日志关联、消息/异常脱敏、访问记录内容，以及客户 HTTP 头/体 traceId 一致；终态 access 日志可能在 MDC 恢复后写入，不承诺其 traceId 一致。完整启动和实际过滤器顺序由专用环境人工验收，不新增项目集成测试。

**arch-test-adoption**

- `ArchitectureTest` 采用 `ColaArchRules.recommended("io.yggdrasil.labs.midgard")`，覆盖 Domain 无框架依赖、Client 层约束、无循环依赖；保留现有五层规则，避免丢失 Start 访问保护。
- 保留单元测试与 ArchUnit 架构规则；按需复用 Mimir 的纯测试工具，不采用依赖完整 Spring 上下文或外部数据库的测试基类。
- starter-test 中的 ArchUnit 为 optional，不会传递；2.4.0 BOM 仅管理 `archunit` 核心包，`archunit-junit5` 保留现有 test 范围与显式版本。不强制迁移单元测试基类。
- 验收：Domain→Client、Domain 使用持久化注解两类最小违规夹具均被拒绝；现有合法代码通过。

**release-hardening**

- Dockerfile 改为 `RUN --mount=type=secret` 提供 Maven 认证，本地 Docker 命令与 `release.yml` 同步，不再使用含 Token 的 build-arg。
- Release 在版本不低于 main 当前版本时安全回写 revision 并推进 `latest`；main 已恰好进入该版本下一 patch SNAPSHOT 时允许幂等恢复，不重复提交。已有更高 `latest` 阻止推进；所有 Release 共用并发组，版本策略及历史 tag 的可信控制入口见设计。
- 验收：在 fork 中以标记 Token 构建，日志、各镜像层及导出缓存均不含标记；演练最新发布、旧 tag 重发、重复执行三种场景。

**docs-consistency**

- CI 增加 Markdown 链接与索引检查，失效链接使检查失败。
- 按版本顺序从 Start 模块的 Flyway SQL 离线生成 [数据库结构参考](../../generated/db-schema.md)。CI 检查生成内容的一致性，生成和验证均无需 MySQL 或 Testcontainers。
- 技术债清单：关闭本版本满足关闭条件的条目，核对已登记的 TD-014（运行时配置与组件）及登记 TD-015（CO/Cmd/Qry 是否迁入 client 模块）。

## 独立交付

暂无。

## 最终验证摘要

### mimir-upgrade-gates（2026-11-20）

以下为升级初次验收的历史结果；集成测试清理后的当前范围与验证单独记录，不将取消的测试记为通过。

- Parent/BOM 升至 2.4.0，继承四项 PMD/CPD 并启用严格阻断；移除本地测试跳过、Spotless apply 和 Start 重复 Failsafe 配置，保留 `exec` classifier。CI 统一为单个 `build` job，普通 PR 与 Dependabot 均执行 `./mvnw -B -ntp -Pci clean verify`。
- 存量修复仅补公开类型/方法 Javadoc、提取三个重复字面量常量；新增 Infrastructure 仓储/转换测试、现有异常 Handler 回归测试，补 App 更新边界。HTTP 契约、业务及数据库语义未调整。
- 环境：WSL、Temurin 17.0.19、Maven Wrapper 3.9.16。7 模块的 `dev`、`precheck`、`ci` 有效模型核对通过；全模块生产编译通过。CI YAML 解析、触发范围/权限/统一命令断言通过；未运行 actionlint 或远端 CI。
- 本地 `./mvnw -B -ntp -Pci verify -DskipITs` 与 `./mvnw -B -ntp -Pprecheck verify -DskipITs` 均通过。另从当前已跟踪及非忽略新增文件建立无旧构建产物的临时普通副本，同一 CI 命令通过；构建后副本内所有复制的源码、配置和文档内容保持一致。未清理原工作区构建目录，不将本次命令写作已执行 `clean verify`。
- 新副本实际执行 **57 项单元/架构测试，0 失败、0 错误、0 跳过**；6 个子模块的 24 份生产/测试 PMD/CPD XML 均存在且零违规、重复及处理错误。四个业务模块实际接受 JaCoCo 阈值检查，结果如下。

| 模块 | 指令覆盖率 | 分支覆盖率 |
| --- | --- | --- |
| Domain | 82.86% | 100.00% |
| App | 97.67% | 79.17% |
| Adapter | 72.49% | 78.57% |
| Infrastructure | 98.74% | 100.00% |

- Client 当前仅包结构，无测试执行数据；Start 的唯一生产类 Application 被 Parent 排除，覆盖率报告无可计量类。两者不记为覆盖率达标。
- 独立临时副本中先验证 Domain 正常基线，再分别注入失败单测、失败 IT、覆盖率不足、格式、生产/测试 PMD、生产/测试 CPD、Enforcer 禁止依赖，**9 组均返回非零且失败来自预期门禁**。IT 使用不依赖数据库的独立夹具，只证明 Failsafe 的运行与结果验证，不代替真实 MySQL IT。
- **当时的边界**：当时 Docker Desktop Linux 引擎不可用、WSL 无 Docker socket；用户先确认容器验收待验证，8 项 CustomerApiIT 未运行，真实应用/MySQL/Flyway 与远端 CI 不记为通过。初次升级已分阶段提交，未推送远端。

### 集成测试清理

- **范围调整**：用户随后明确要求清理集成测试，今后不在项目中编写集成测试；因此撤销此前的容器测试及失败 IT 夹具验收要求，保留单元、standalone MockMvc 和 ArchUnit 测试。真实运行或数据库迁移验证按需人工执行，不因删除测试而自动通过。
- 删除 CustomerApiIT 及专用容器数据源测试资源，移除 Start 的 Testcontainers 直接依赖，根 POM 将继承的 Failsafe `default` execution 绑定到 `none`。生产环境配置及数据库迁移保留。
- 本地 `./mvnw -B -ntp -Pci verify` 通过，**未传 `-DskipITs`**；57 项单元/架构测试全部通过，覆盖率、格式及四项 PMD/CPD 保持通过，日志无 Failsafe 生命周期执行。7 模块有效模型均确认集成测试绑定已取消。
- 默认 `./mvnw -B -ntp verify dependency:tree '-Dincludes=org.testcontainers:*'` 通过；各模块实际依赖树中无 Testcontainers。已删除测试源码和容器测试资源，没有将集成测试改名迁入 Surefire。
- 本次清理纳入本地提交，未推送；远端 CI 尚未验证。

### error-contract-r（2026-11-21）

- 已实现五接口显式 R、Mimir 错误定义与字段/对象校验，删除本地 Advice、ErrorResponse 和旧 Handler 测试并提供隔离合同测试替代。App 分页只规范化一次，总数保持 Long；Repository 双查询、V1、version、影响行数语义及其他项目未改。
- 邮箱 100/101、电话 null/空串/20/21、空更新、空白姓名和分页纠正具有聚焦测试；Domain 邮箱 101、电话 21 及请求空白姓名校验取得真实 Red/Green。21002 仅定义与 Handler 映射，不代表真实版本冲突已实现。
- 已在沙箱内执行 T2 的 42 个领域/分页/校验场景与 T3 的 70 个 HTTP/受管序列化/追踪场景，均为零失败、零错误、零跳过。standalone 显式使用真实 Mimir Handler、JacksonConfig customizer 与 Validator，AppService stub 只提供边界预设值，不模拟数据库或声称自动配置已验证。
- 最终将上述场景与现有 ArchUnit 规则合并定向执行，共 **113 项通过，0 失败、0 错误、0 跳过**。这是可运行的定向集合，不是未筛选的完整回归；原 Mockito 测试保留且未被这些测试替换。
- `./mvnw -o -B -ntp -Pci verify -DskipTests -Djacoco.skip=true` 在全部 7 模块通过，提供生产/测试编译、Spotless、Enforcer、生产/测试 PMD/CPD 的静态证据；该命令刻意不运行测试或覆盖率，不能称为完整 CI 门禁通过，不复用旧 JaCoCo 结果。
- **已解决的测试环境限制**：原 App Mockito 套件最初在沙箱内出现 33 项 Byte Buddy self-attach 初始化错误，沙箱外测试也曾被自动审批拒绝。用户随后明确批准本次沙箱外离线验证；未改 MockMaker 或增加 javaagent 配置。
- **最终完整本地门禁**：`./mvnw -o -B -ntp -Pci verify` 在授权环境中执行成功，无 skipTests/skipITs/jacoco.skip 参数。全部 **209 项测试通过，0 失败、0 错误、0 跳过**，包括此前受限的 App、Controller 与 Infrastructure Mockito 套件；生产/测试编译、Spotless、Enforcer、24 份 PMD/CPD XML 均通过，未执行集成测试。日志为 `/tmp/midgard-error-contract-full-ci.log`；以本次完整运行的实际报告为准。

| 模块 | 本次指令覆盖率 | 本次分支覆盖率 |
| --- | --- | --- |
| Domain | 88.68% | 100.00% |
| App | 97.74% | 84.62% |
| Adapter | 64.29% | 83.33% |
| Infrastructure | 99.14% | 97.92% |

- 四业务模块实际通过 60% 指令/50% 分支阈值；Client 无可计量实现、Start Application 被继承规则排除，不记为它们覆盖率达标。
- **其他边界**：真实 MySQL 唯一键错误形状、Spring 自动装配、前端/E2E 与远端 CI 未验证；TD-009/010/011 保留各自剩余验收条件。本批方案已提交为 f5e1ebc，实施改动后续已本地提交为 56a8716；该次交付未推送。

### data-consistency（2026-11-27）

- **实现范围**：新增 V2（审计列改名、主体与 version），V1 内容和文件名不变；Domain/CO 携带 Integer version，更新请求/Cmd 必填 version，创建为 0、成功更新递增。局部 JSON 解析拒绝小数、数字字符串、布尔值及类型溢出；输入版本/空更新在仓储访问前拒绝，旧版本优先于业务字段合并与邮箱预查。
- **持久化边界**：插入/更新恰好影响 1 行才成功；零行更新以同事务固定 FOR UPDATE 当前读区分 20001/21002，失败不回填预增版本、不自动重试。审计复用真实 Mimir Handler 和 system AuditorProvider 示例，创建信息禁止更新。分页改为 findPage、PageConverters 与 PageResult.map，不再额外 count；一次分页调用仍可有 count/records 两条 SQL。
- **实现与环境**：原代码基线 56a8716，本地开发期间其他任务仅新增 aa31df9 的文档交叉引用提交，方案已本地提交为 9120bca，实现已本地提交为 7ec180b。WSL、Temurin 17.0.19、项目 Maven Wrapper；正式 Mimir 2.4.0，实际测试依赖 MyBatis-Plus 3.5.18.1。POM/依赖版本、发布配置、其他项目未改。
- **聚焦 Red/Green**：领域 Serializable、审计列元数据、仓储零行假成功、直调缺版本以及 JSON 小数/数字字符串接受路径均取得预期断言失败及后续 Green。Mockito 沙箱 self-attach 限制按准确离线命令的沙箱外自动授权处理，未改 MockMaker 或增加 javaagent。日志在 `/tmp/data-consistency-t1-*.log`、`/tmp/data-consistency-t2-*.log`、`/tmp/data-consistency-t3-*.log`，不将初始化错误当作行为 Red。
- **完整本地门禁**：`./mvnw -o -B -ntp -Pprecheck verify` 与 `./mvnw -o -B -ntp -Pci clean verify` 均成功，无 skipTests/skipITs/jacoco.skip 参数。最后一次从干净构建目录执行，实际发现 **14 套、274 项测试，0 失败、0 错误、0 跳过**；Spotless、Enforcer、覆盖率及 **24 份生产/测试 PMD/CPD XML** 均通过，报告零违规、重复及处理错误。日志分别为 `/tmp/data-consistency-precheck-final.log`、`/tmp/data-consistency-ci-final.log`。App 输入校验提取为私有方法以满足原 PMD 复杂度门槛，未降低阈值。

| 模块 | 本次指令覆盖率 | 本次分支覆盖率 |
| --- | --- | --- |
| Domain | 100.00% | 100.00% |
| App | 98.51% | 91.18% |
| Adapter | 64.58% | 85.71% |
| Infrastructure | 99.28% | 98.39% |

- 四业务模块实际通过 60% 指令/50% 分支阈值；Client 无可计量实现、Start Application 被继承规则排除，不把二者记为覆盖率达标。全部测试仍为单元、standalone/受管序列化与 ArchUnit，没有新增 Spring 上下文或外部 I/O 集成测试。
- **独立审查与文件验证**：持久化/迁移和 App/Adapter 分别完成独立代码审查，未发现实质缺陷，综合 PASS（4.0/5）。真实 Mapper SQL/乐观锁插件的纯单元测试验证版本条件、预增、创建审计字段保护、锁查询 SQL 与无二级缓存；这些不证明真实数据库锁/事务行为。普通及可执行 JAR 各含一份字节一致的 V1/V2，本次文档链接/锚点与差异检查通过。
- **剩余验收**：未执行真实 MySQL 空库初始化、V1→V2/Flyway validate、RR 受控交错、实际 Spring 装配或 HTTP 数据库链路；远端 CI、Asgard/Bifrost 消费亦未验证。按计划 T5 在明确授权的专用环境执行；迁移前实际结构须与 V1 预期 DDL 比对，含 idx_email 缺失的拒绝预演。TD-005/TD-012 保持开放，不以源码、打包或隔离测试关闭。本批已分阶段本地提交，未推送。

### mimir-runtime-adoption（2026-11-28）

- **实现范围**：移除四项 COLA 组件、根 BOM/property、包扫描与 Client 基类说明，保留 COLA 分层理念及 MapperScan。删除本地日志 XML/CORS，显式选择 Mimir container/text、四组凭据脱敏、访问日志及精确 logger 级别；关闭 Bean 覆盖。客户 API/version、V1/V2、依赖版本及发布配置不变。
- **配置边界**：默认激活 local（应用 DEBUG、开发 CORS 开）；仅 `(local | dev) & !test & !prod` 启用 CORS。默认明确 Origin 为 http://localhost:5173，框架路径为 `/**`，不保留 localhost 任意端口；保留原方法/凭据/Content-Disposition 并暴露 X-Trace-Id。已有用户 local 文件未改。请求处理期日志与响应追踪沿用框架，终态访问日志不承诺有相同 traceId。
- **环境与聚焦验证**：基线 5246d96，方案已本地提交为 1bdfeb5、实现已本地提交为 5065183；WSL、Temurin 17.0.21.1、项目 Maven Wrapper、Mimir 2.4.0。先确认旧配置缺失 logging.config 的预期断言失败（1 failure、0 errors），配置后 Green；随后新增 runtime 3 套 **38 项**隔离测试通过，真实 EPP/Filter/converter 均使用公开入口。日志为 `/tmp/midgard-runtime-config-red.log`、`/tmp/midgard-runtime-config-green.log`、`/tmp/midgard-runtime-tests.log`。
- **测试边界**：YAML helper 仅验证受控 profile 文档选择与 Binder，不冒充实际 ConfigData/自动注册；日志转换器用单独 classloader 隔离上游静态快照，Logback API 共用，局部内存 Context/事件不修改全局规则，访问 logger/MDC 在测试后恢复。没有新增 Spring 上下文、数据库、浏览器、服务器或磁盘日志集成测试；真实装配与实际 stdout 仍待验收。
- **完整本地门禁**：`./mvnw -o -B -ntp -Pprecheck clean verify`、`./mvnw -o -B -ntp -Pci clean verify` 均成功，无 skipTests/skipITs/jacoco.skip。最终干净构建共 **17 套、312 项测试，0 失败、0 错误、0 跳过**；此前 274 项有效用例保留。Spotless、Enforcer、覆盖率及 **24 份生产/测试 PMD/CPD XML** 均通过，无违规、重复或处理错误；日志为 `/tmp/midgard-runtime-precheck.log`、`/tmp/midgard-runtime-ci.log`。Mockito 测试使用准确离线命令的沙箱外 self-attach 权限，未改 MockMaker/javaagent。

| 模块 | 本次指令覆盖率 | 本次分支覆盖率 |
| --- | --- | --- |
| Domain | 100.00% | 100.00% |
| App | 98.51% | 91.18% |
| Adapter | 91.18% | 85.71% |
| Infrastructure | 99.28% | 98.39% |

- 四业务模块实际通过既有阈值；Client 无可计量实现，Start Application 被继承规则排除，不记为两者覆盖率达标。Adapter 指令比例变化包含删除本地 CorsConfig 的影响，不将其单独视为新增业务测试覆盖。
- **依赖/制品/审查**：`./mvnw -o -B -ntp dependency:tree '-Dincludes=com.alibaba.cola:*'` 在全部 reactor 模块成功且无匹配组件（`/tmp/midgard-runtime-cola-tree.log`）。普通/exec JAR 无本地 XML/CorsConfig，exec 无 COLA JAR，保留 spring-aop/tx/jdbc；打包 YAML 与源码一致，container.xml 及其两个 include 资源可从 log starter 解析。独立审查未发现实质缺陷，综合 PASS（4.0/5）；文档链接、锚点及差异检查通过。
- **待验收**：未启动完整应用或连接专用 MySQL，未核验真实 Bean 冲突、过滤器注册/顺序、冷启动日志/文件输出、真实客户 HTTP 和浏览器读取 X-Trace-Id；远端 CI、Asgard/Bifrost 消费亦未验证。按计划 T4 在获准的目标环境执行，可与 data-consistency 的运行验收共用环境，但分别判断结果。TD-014 保持开放，本批已分阶段本地提交，未推送。

### arch-test-adoption（2026-11-30）

- **实现范围**：`ArchitectureTest` 新增 Mimir 推荐组合，保留原五层、`consideringAllDependencies()` 和 Start 保护；新增 `ArchitectureRulesTest` 与六层测试夹具。直接求值项目实际规则字段，验证合法业务链/启动装配、Domain→Client、Client→App、真实 TableName 注解、Spring 类型、业务层→Start 与循环专属诊断；生产扫描实际包含四业务层且排除测试/夹具。无生产代码、POM、依赖版本或其他项目变更，不迁移测试基类。
- **环境与 Red/Green**：基线 `af03830`，WSL、Temurin 17.0.21.1、Maven Wrapper 3.9.16、Mimir 2.4.0、ArchUnit 1.5.1。先以旧规则求值 Domain→Client 与真实持久化注解夹具，取得 **2 项预期断言失败、0 errors**；接入后核心集合 4 项通过，完整聚焦集合 **11 项通过**（9 项规则接线回归、2 项生产架构规则）。日志为 `/tmp/midgard-arch-red.log`、`/tmp/midgard-arch-core-green.log`、`/tmp/midgard-arch-focused.log`。
- **完整本地门禁**：`./mvnw -o -B -ntp -Pprecheck clean verify` 与 `./mvnw -o -B -ntp -Pci clean verify` 均成功，无跳过测试或覆盖率参数。最终干净构建报告为 **18 套、322 项测试，0 失败、0 错误、0 跳过**，保留此前 312 项并增加 10 项；Spotless、Enforcer、覆盖率及 **24 份生产/测试 PMD/CPD XML** 均通过，无违规、重复或处理错误。日志为 `/tmp/midgard-arch-precheck-final.log`、`/tmp/midgard-arch-ci-final.log`。沙箱内首次预检被既有 App Mockito self-attach 初始化限制阻断，随后同一离线命令经沙箱外执行权限复验成功；未改 MockMaker 或添加 javaagent。
- **覆盖率边界**：Domain 指令/分支 100%/100%，App 98.51%/91.18%，Adapter 91.18%/85.71%，Infrastructure 99.28%/98.39%，四业务模块通过既有阈值；Client 无可计量实现、Start Application 被继承规则排除。本次只补架构防回归，不将这些比例归因于新增业务测试覆盖。
- **制品与审查**：普通、exec、sources 与 javadoc JAR 均不含新增测试/夹具。独立只读代码审查无实质发现，公共 policy 综合 PASS（4.0/5）；本地文档链接/锚点与差异检查通过。TD-013 的合法代码通过、两类核心违规拒绝及门禁关闭条件已满足，按本地证据关闭。
- **交付边界**：本批随本次提交交付，未推送，远端 CI 未验证，不复用历史 PR 的成功结果。未启动 Spring 或访问真实数据库/外部服务；其他需求的运行、迁移、浏览器与消费验收保持各自边界，不随本项关闭。

### release-hardening（2026-12-01）

- **本地实现**：Docker三次Maven调用均采用required settings secret、显式`-s`与新repository cache id，删除凭据ARG、持久配置及代理回显；本地使用 Docker CLI 挂载外部 settings。发布候选构建和镜像构建两个 job 独立生成临时配置，Maven均显式使用配置，结束清理。
- **版本与发布控制**：固定control/source SHA，校验正式版本、tag及main祖先关系；全Release共享queue。镜像先推版本tag，创建/更新Release保留原Latest身份，然后重读main与Docker/GitHub Latest较高版本，按advance/retry/historical策略决定共享推进。main正常快进推送，不自动rebase/pull/force；未知远端状态失败。各写入阶段前复核，记录阶段完成/失败，允许部分完成后的幂等恢复，不声称跨系统原子性。
- **按用户决定收敛**：2026-12-01用户选择“保留XML/版本逻辑，远端操作复用gh、Git、Docker”。保留`maven_settings.py`和纯`release_policy.py`，编排由`release.sh`调用现有CLI，不保留自写Python HTTP/API客户端。本批最终涉及四份工作流：CI 负责并发控制和报告留存，Release Please 支持手动恢复版本提案，Create Tag 按合并 PR 补 Tag，Release 校验候选并协调镜像和版本推进。
- **本地验证（测试文件清理前的历史结果）**：WSL、Python 3.14.10；本次实施的临时测试集合 **59项通过**，覆盖XML/代理/权限、凭据无argv/日志、含逗号/引号路径和信号清理、纯版本策略、单镜像与无序多平台元数据，以及gh/Git/Docker进程替身下的新版/旧版/重复/缺tag/非main祖先/移动tag/403/非快进/部分失败/skipDocker路径。日志`/tmp/midgard-release-final-tests.log`。旧无条件版本回写、凭据argv、取消清理及CSV路径取得过有意义的Red/Green；缺少jq导致的早期本地失败仅为环境发现，最终实现不依赖jq，不记为行为Red。
- **独立审查**：凭据与发布编排分别完成独立只读审查；修复secret路径CSV转义、重复Git认证头、坏API响应字段的失败传播及默认平台variant兼容等发现，补齐部分成功日志。复核无剩余实质问题，公共policy综合PASS（4.0/5）；结论不替代真实Docker/远端验收。
- **静态验证**：使用现有系统Python/PyYAML解析Release YAML，核对全局queue、所有checkout不持久化认证、各Maven settings与job依赖；14段内嵌Bash及build/release脚本语法、Python AST、文档链接/锚点、差异检查通过。本批不涉及Java逻辑/依赖，未重跑Java测试，也不把此前322项历史通过记成本批执行结果。actionlint、shellcheck当前不可用，未安装或声称通过。
- **最终文件范围**：按用户2026-12-01要求删除本次新增的4个测试文件，只保留正式使用的maven_settings.py、release_policy.py及release.sh；使用指南已移除测试入口。上述59项是删除前的验证记录，不是当前仓库仍可运行的测试套件，正式脚本内容未因清理改变。
- **CI 优化复验**：同一 PR 或分支取消过期普通 CI。发布候选先设置正式 revision，再执行完整 Maven 门禁；兼容版本见[工作流说明](../../../.github/Workflow.md)。本次在临时 1.3.0 候选副本执行离线 `-Pci clean verify`，322 项测试全部通过，生成 `start-1.3.0-exec.jar`。报告路径匹配 18 份 Surefire、5 份 JaCoCo、24 份 PMD/CPD XML。已核对失败传播和 7 天留存配置，远端上传与调度待验收。
- **故障恢复**：Release Please 支持在 main 手工重跑。补 Tag 使用已合并发布 PR 的编号和提交，已有同提交 Tag 时输出同版本 Release 的恢复命令。恢复共享状态前核对 GHCR 版本镜像 digest。操作步骤见[故障恢复](../../../.github/Workflow.md#4-处理发布故障)。
- **验收未完成**：WSL Docker Desktop shim仍提示当前发行版未启用Docker，未启动/修改环境；未执行真实构建、依赖认证、日志/层/config/provenance/导出缓存/repository mount/runner cache标记检查，也未执行fork发布、并发、tag漂移或恢复演练。本批已本地提交 8f4a044，远端 CI 与发布演练待验收，TD-007/008 保持开放。T5须在可用专用环境及明确fork/发布操作授权下执行；本地进程替身不作为真实远端证据。

### Release CodeQL 修复（2026-12-02）

- **范围**：修复PR #109发布工作流中的候选检出/执行边界及Docker action浮动版本。宿主只运行固定控制代码；候选源码由固定SHA归档为数据，Maven在无宿主Git/home/Docker socket、Actions令牌或共享Maven缓存的独立容器内运行，仅挂载依赖读取settings。构建门禁和三个原始提交的历史恢复例外保持原策略。
- **产物边界**：宿主拒绝归档及JAR/XML路径中的链接、越界和特殊文件；检查唯一exec JAR的Main-Class，以同次artifact ID和SHA-256固定。发布job用可信Dockerfile的release阶段复制该JAR，保持原运行用户/启动参数和amd64、arm64平台，不重复运行候选Maven或提供写权限Maven凭据。默认本地多阶段构建入口保持原流程；运行镜像cache scope切到release-runtime-v2，未清理旧cache。
- **本地验证**：WSL、系统Python 3.12/PyYAML 6.0.1；临时回归20项通过（`/tmp/midgard-release-security-tests.log`），覆盖文件/报告链接拒绝、JAR清单与摘要、Docker参数/环境/清理、正常及历史门禁、失败传播、权限与同次产物传递，并以当前及三个历史tag实际Git归档验证源码兼容、历史CHANGELOG按固定blob读取。YAML、全部12段内嵌Shell及发布Shell语法、Python AST、文档链接和差异检查通过；四个Docker action六处引用固定官方发布对应完整SHA，新增download-artifact也固定官方SHA。
- **未覆盖**：Docker Desktop当前未对该WSL启用，未更改环境；临时Docker替身只验证调用和门禁，不证明真实容器隔离/清理、依赖认证、BuildKit阶段裁剪、层/缓存或远端发布成功。actionlint/CodeQL本地未提供，远端CodeQL/CI及fork恢复演练仍待验证。未提交、推送或触发任何远端写入；TD-007/008验收范围继续开放。

### docs-consistency（2026-12-01）

- 修正 README 中尚未接入的中间件、启动命令及分层说明，核对实际提交与遗留技术债。前后端共享规则仍以 [HTTP 契约](../../design-docs/arch-api-contract.md) 为准。
- CI 接入当前本仓 Markdown 链接、片段与索引检查。使用本地同级 Asgard 检出额外核对跨仓引用；临时负例覆盖断链、片段和需求登记遗漏。远端 CI 尚未执行。
- 快速开始从外部 `config/` 加载本地配置，Start 资源打包同时排除旧位置的 `application-local.yml`。在临时副本使用无敏感信息的配置执行离线 Maven 打包，薄 JAR、exec、sources 和 javadoc JAR 均未包含该文件，exec JAR 保留配置示例。
- 数据库结构从 Start 的 V1/V2 SQL 离线生成，包含 10 个字段及 3 项主键/索引。日常文档校验无需 MySQL、Docker 或 Testcontainers。TD-001/002 按文档范围关闭，TD-014 保留运行验收，TD-015 登记为待评估。

### 发布收尾（2026-12-12）

- 更新邮箱时按数据库比较规则排除当前客户，保留创建查重、旧版优先返回 `21002` 和唯一索引冲突兜底。MapStruct 显式忽略创建时的 id、status、version 和更新时由路径提供的 id。
- JDK 17、Maven Wrapper 3.10.3 在临时源码副本离线执行 `-Pprecheck clean verify` 和 `-Pci clean verify`，各 329 项测试通过，无失败、错误或跳过。两处未映射警告均已消除。仓储用例检查 SQL 条件与绑定参数，实际 MySQL 比较与并发行为仍待环境验证。
- [main 基线 5b61b61](https://github.com/Yggdrasil-Labs/midgard-backend-template/actions/runs/48796908717) 的 CI 通过（322 项，无跳过），CodeQL 通过；随后已于 2026-12-13 合入 PR #111 至 [main d77c1fc](https://github.com/Yggdrasil-Labs/midgard-backend-template/actions/runs/49069975441)（CI 与 CodeQL 均通过）。[版本 PR #55](https://github.com/Yggdrasil-Labs/midgard-backend-template/pull/55) 文件已更新为 1.3.0，标题仍为 `chore(main): release 1.2.1`；因 `release-please.yml` 使用 `GITHUB_TOKEN`，PR CI 未自动触发。

### 发版前本地修复（2026-12-26）

- `.github/workflows/ci.yml` 中 `actions/setup-java@v6.3.0` 固定为对应 commit SHA `d1374f8ac74474200d16ef8ecee22c7ae7a51880 # v6.3.0`，与其余工作流供应链固定规范一致。
- 同步本页远端 `main` 基线与 PR #55 状态记录。`Dockerfile` 暂维持 `maven:3.9-eclipse-temurin-17`（待有可用 Docker 环境后再评估与 Maven Wrapper `3.10.3` 对齐，避免无容器验证直接改基础镜像标签）。
- 本地验证：`python3 scripts/check-docs.py --check-siblings`（0 错误）、`python3 scripts/export-db-schema.py --check`（一致）、`ci.yml` YAML 解析与 `git diff --check` 均通过。本轮未修改 Java 源码，未重跑 Maven 门禁；改动尚未提交或推送。

## 风险与遗留债务

- **外部前置已满足**：Mimir 2.4.0 已正式发布；各需求仍按内部依赖顺序推进。
- **已接受的跨项目破坏**：API 契约变更后，Bifrost E2E 现有 Customer CRUD spec 将失败。1.3.0 不修改 Bifrost，验收不包含 E2E 通过；该决定由用户于 2026-11-11 规划时确认。
- **不兼容契约变更**：基于本模板派生的项目升级 1.3.0 需同步前端。
- **本版本不处理**：认证鉴权（仅预留 `AuditorProvider`）、CO/Cmd/Qry 迁入 client 模块（TD-015）、nacos/dubbo/feign 引入、对 Mimir 的额外修改。
