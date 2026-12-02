# 架构测试接入实施方案

**归属版本**：1.3.0
**需求**：arch-test-adoption
**关联**：[版本记录](../release.md)、[TD-013](../../tech-debt-tracker.md#td-013架构测试未覆盖部分已声明边界)

## 目标与范围

在 Start 模块接入 Mimir 2.4.0 的 `ColaArchRules.recommended("io.yggdrasil.labs.midgard")`，补齐 Client 访问约束、Domain 框架隔离和根包直接子包之间的循环检测，同时保留现有五层访问保护。用隔离的合法与违规夹具证明规则生效，满足 TD-013 的关闭条件。

本需求只改架构测试及必要说明，不调整生产模块依赖、业务代码或架构原则。测试仍为纯 ArchUnit/JUnit，不启动 Spring、数据库或外部服务；不迁移现有 Mockito/standalone 测试基类。本需求为单模块测试改造，设计决策与验收集中在本文，不另建 spec/design。

本文是后续实施输入；方案编写和审查不代表代码已实施或门禁已通过。

## 当前事实与技术依据

- 基线：本地 `develop`，HEAD `af03830`；根 Parent/BOM 已采用 Mimir 2.4.0。当前 [ArchitectureTest](../../../../start/src/test/java/io/yggdrasil/labs/midgard/start/ArchitectureTest.java) 仅有 Start、Adapter、App、Domain、Infrastructure 五层规则，使用 `consideringAllDependencies()`，排除测试类。
- [架构约束](../../../../ARCHITECTURE.md) 已禁止 Domain→Client 及领域持久化映射。Client 目前只有 package-info；因此当前生产代码通过不能单独证明 Client 规则有效，必须用有实际类型的夹具验证。
- 已核对 Mimir 仓库 `v2.4.0` 标签的 `ColaArchRules`、`LayerRules` 和规则自测，并通过本地正式版 JAR 的 `javap -c` 核对公开组合入口。推荐规则包括五个业务层（含 Client）、Domain 框架隔离和根包直接子包无循环；它只检查声明层之间的分层依赖，Start 不在其分层约束中。至少需要导入两个有类的业务层；Domain 缺失时框架隔离子规则允许通过。
- Domain 框架隔离的实际禁止范围为 Spring、MyBatis、MyBatis-Plus、javax/jakarta Servlet 与 JPA；不是禁止所有第三方类型。领域层现有 `mimir-boot-common`、Java 标准类型与 Commons 工具不因本次接入被扩大禁止。
- [Start POM](../../../../start/pom.xml) 已显式声明 test 范围的 `archunit-junit5:1.5.1` 和 Mimir Test Starter。正式 Parent/BOM 2.4.0 管理的是 `archunit:1.5.1`，没有管理 `archunit-junit5`；Test Starter 的 ArchUnit 为 optional。保留当前显式 JUnit5 聚合依赖及版本，不修改 POM 或升级依赖。
- Mimir `BaseUnitTest` 会接入 Mockito 与测试环境清理，对本次纯架构测试没有收益；`BaseWebTest`、`BaseIntegrationTest` 不符合本项目隔离测试范围。本次直接使用架构规则，不强制继承测试基类。

上游依据：[ColaArchRules](https://github.com/Yggdrasil-Labs/mimir-boot/blob/v2.4.0/mimir-boot-starters/mimir-boot-starter-test/src/main/java/com/yggdrasil/labs/test/arch/ColaArchRules.java)、[LayerRules](https://github.com/Yggdrasil-Labs/mimir-boot/blob/v2.4.0/mimir-boot-starters/mimir-boot-starter-test/src/main/java/com/yggdrasil/labs/test/arch/LayerRules.java)。这些是固定版本源码依据，不从上游当前工作区推断正式版行为。

## 关键决策与行为契约

1. 在现有 `ArchitectureTest` 中新增推荐组合的 `@ArchTest` 规则，保留现有 `layerDependencies` 原语义。重叠的业务层检查可接受；不能为了去重丢失 Start 保护或改变原有全依赖检查范围。生产扫描保持完整根包和 `DoNotIncludeTests`，不得通过忽略类、冻结违规或缩小扫描掩盖失败。
2. 生产代码须同时满足原有规则与推荐规则。额外保证：Domain→Client 拒绝，Client→App 拒绝；Domain 使用真实 MyBatis-Plus 持久化注解拒绝；根包直接子包循环拒绝。Start→Adapter/Infrastructure 装配仍允许，业务层→Start 仍拒绝。
3. 新增 `ArchitectureRulesTest` 对规则进行正反例验证。测试使用生产入口的实际规则字段，不复制一份近似规则；需要局部诊断时可额外求值推荐组合的公开子规则，但不能只测试子规则而漏掉项目组合入口。
4. 夹具只放 Start 的 `src/test/java`，包名位于实际根包下的 `domain/archfixture`、`client/archfixture` 等对应层。测试以明确类列表导入单个场景，不扫描所有夹具；生产扫描排除测试类，并断言导入集合不含夹具类型。夹具不是生产类型，不打入普通或可执行 JAR。
5. 推荐规则的分层数量保护、以及旧规则要求五层存在，不能冒充业务违规：为每个场景补齐所需层的无依赖标记类；合法控制组使用同一套标记。负例须断言违规报告包含预期源/目标类型（注解负例包含真实注解全名），不能仅断言任意 `AssertionError`。

## 任务与依赖

按 T1 → T2 → T3 串行实施；三项都涉及同一测试契约，不并行写入。

### T1：接入推荐组合并保留现有保护

**文件**：Modify `start/src/test/java/io/yggdrasil/labs/midgard/start/ArchitectureTest.java`。

- 新增推荐组合规则；保留旧规则及完整生产扫描。必要说明使用中文注释，解释 Start 保护的保留原因。
- 首次执行先确认基线与导入范围，保证生产层中实际导入 Adapter/App/Domain/Infrastructure 的代表类型；Client 没有实体类型不人为补生产占位类。

**验收**：当前生产类同时通过两套规则；导入范围非空且上述四业务层均有类，夹具和其他测试类不进入生产扫描。出现真实存量违规时先定位，不改生产代码或放宽规则迁就结果。

### T2：补规则接线与违规回归

**文件**：

- Create `start/src/test/java/io/yggdrasil/labs/midgard/start/ArchitectureRulesTest.java` — 规则接线、生产导入断言及正反例验证。
- Create Start 模块 `src/test/java/io/yggdrasil/labs/midgard/{start,adapter,app,domain,infrastructure,client}/archfixture/` 下的最小 Java 类型 — 对应层的合法控制组与违规场景；只创建实际需要的文件，命名由实现者决定。

**验证矩阵**：

| 场景 | 明确的判断依据 |
| --- | --- |
| 合法业务链 Adapter→App→Domain、Infrastructure→Domain，Adapter/App→Client | 推荐组合及现有规则通过；以实际字段/方法依赖形成有效字节码 |
| 合法 Start→Adapter/Infrastructure | 两套规则通过，证明没有误伤装配 |
| Domain→Client | 推荐组合拒绝，报告同时指向领域源类型及 Client 目标类型 |
| Client→App | 推荐组合拒绝，报告指向契约层源类型及应用层目标类型 |
| Domain 类型标注真实 `com.baomidou.mybatisplus.annotation.TableName` | 推荐组合拒绝，报告包含领域类型与注解全名；不伪造框架类 |
| Domain 依赖真实 Spring 类型 | 推荐组合拒绝，报告包含领域类型与 Spring 目标类型 |
| 业务层→Start | 现有项目规则拒绝，报告指向源类型与启动层目标类型 |
| App/Domain 双向依赖形成环 | 推荐组合报告循环及两端类型；若同时有分层错误，仍需确认循环诊断存在 |

**验收**：

- 每个场景独立构造输入；合法控制组通过，负例因预期架构违规被捕获，测试本身成功。编译失败、层数量不足或缺层不算负例证据。
- 对 TD-013 两个核心缺口取得 Red/Green：先以原项目规则评价有完整层标记的 Domain→Client 与持久化注解场景，确认原规则漏报导致新断言失败，再用实际推荐组合使断言通过。之后保留稳定的接线回归，不要求长期保留旧规则漏报断言。
- 不依赖 Mockito、自附加 agent、运行中应用或外部 I/O。测试发现数变化须与新规则及新增用例对应，原有非架构测试保留。

### T3：验证门禁与同步交付说明

**文件**：

- Modify `docs/engineering/development.md` — 在既有测试范围下说明架构规则入口、Start 补充保护及夹具隔离方式，不复制上游完整规则实现。
- Modify `docs/active/tech-debt-tracker.md` — 按 TD-013 关闭条件登记正反例与实际门禁证据；证据齐备才关闭，其他 TD 不随本项关闭。
- Modify `docs/active/1.3.0/release.md` — 集中登记实施结果、测试/静态检查及远端验证边界；本 Plan 不写执行状态。

**验证顺序与验收**：

1. 聚焦执行 `./mvnw -o -B -ntp -pl start -am test '-Dtest=ArchitectureTest,ArchitectureRulesTest' -Dsurefire.failIfNoSpecifiedTests=false`。该参数只允许上游模块没有所选测试；须核对 Start 的两类测试实际发现且零失败/错误/跳过，不能因拼错类名假通过。离线依赖不足时先报告缺口，按环境权限解析，不以下载失败冒充规则失败。
2. 执行 `./mvnw -o -B -ntp -Pprecheck clean verify` 和 `./mvnw -o -B -ntp -Pci clean verify`；不传 skipTests、jacoco.skip 或降低门槛。核对实际 Surefire、覆盖率与生产/测试 PMD/CPD 报告；负例夹具也遵守格式及测试静态检查，不用整包排除规避门禁。
3. 检查普通/exec JAR 均不含新增测试及夹具；检查文档链接、锚点和 `git diff --check`。本需求没有生产类变更，不以覆盖率比例变化声称新增业务覆盖。
4. 全量门禁若遇沙箱内 Mockito self-attach 限制，按环境权限处理并记录实际运行条件，不改 MockMaker、加 javaagent 或跳过原有测试绕过问题。未执行的门禁明确列为未验证。
5. 远端 CI 仅在后续获准推送后核对对应提交，不复用 PR #106 的历史结果证明本批测试。纯架构规则验收不要求真实 MySQL、完整应用或前端；这些仍归原需求的运行验收。

## 决策边界

实现者可在上述契约内决定夹具文件名、用例组织、辅助方法及中文说明。若推荐规则暴露真实生产违规、需要改变架构原则/生产依赖、增加测试依赖或升级版本，先带证据重新对齐；不得静默加白名单、移包、修改业务语义或弱化门禁。提交、推送与发布分别等待明确授权。
