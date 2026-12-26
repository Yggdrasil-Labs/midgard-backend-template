# 开发与协作指南

面向 Midgard 维护者及 Agent。模板使用方法见 [README](../../README.md)，文件与文档准入见[治理规范](../standards/documentation-governance.md)。

## 开始工作

1. 确认当前任务是分析、方案对齐还是实施，核对仓库和 `git status --short`，识别并保留已有改动。分析与评估默认只读，阶段性方案认可不自动授权后续实施。
2. 阅读目标实现、相关测试和对应约束，说明当前行为、目标、影响范围、可选方案及验证缺口；按兼容性和影响面判断风险，不用修改行数代替影响评估。
3. 方案和实施范围明确后，按[版本与需求规则](../standards/documentation-governance.md#版本与需求)确定归属版本和文档组合。版本未确定时先对齐归属；新增文件前明确持续用途及唯一维护位置。
4. 用户明确要求实施后，按计划小步修改并补充必要测试。暂停或改变方向时停止原任务，先说明已产生的差异，再按授权处理。
5. 使用项目实际环境与 Maven Wrapper。WSL 的 Node、Java、Python 由 mise 管理，项目配置和当前 mise 状态优先；需要时显式使用 mise 环境，不假定子进程继承了登录 shell 环境。

## 定位修改位置

| 改动 | 文件归属与检查范围 |
| --- | --- |
| HTTP 请求、响应、参数校验 | Adapter 的 Controller、Request、Convertor；同时检查前端或实际调用方 |
| 用例编排、事务、应用输出 | App 的 AppService、Cmd/Qry、CO、Assembler；按复杂度拆分 Executor |
| 业务规则、领域模型 | Domain；新增对象遵循现有聚合命名与依赖边界 |
| 持久化、外部系统集成 | Infrastructure 的 Repository 实现、DO、InfraConvertor 与适用 Gateway |
| 跨服务契约 | Client；当前仅有包结构预留，新增接口或 DTO 时同步使用方与兼容说明 |
| 装配与运行配置 | Start；不把业务规则放入启动模块 |
| 数据库结构 | 迁移唯一维护在 Start 模块的 `src/main/resources/db/migration`，按[数据库迁移规则](#数据库迁移)新增版本 |
| 回归测试 | 所属模块 `src/test/`；仅编写单元测试、MockMvc standalone 与 ArchUnit 测试 |

本表用于定位，不重新定义[架构约束](../../ARCHITECTURE.md)。不要把建议结构写成已有实现。

## 修改纪律

- 保持 API、配置与数据语义的兼容性；破坏性变化先说明影响和迁移方式，不能默默改变调用方约定。
- 修复缺陷先建立可复现证据；行为变化补对应回归测试，覆盖关键正常路径、边界和失败场景。文字及链接修订使用文档检查。
- 修改领域或协议对象时核对转换链路、校验及返回形状；不得通过跨层直接依赖省略边界。
- 数据库迁移保留已执行版本的语义与校验和，结构演进使用新迁移。
- 格式化属于会修改文件的动作，执行后复核差异；不混入全仓库无关格式改动。多人或代理共用工作区时避免并行 clean 覆盖彼此报告。
- 范围外问题登记已有技术债，不借当前任务顺带扩大实现。

## 数据库迁移

- 唯一维护目录为 `start/src/main/resources/db/migration/`；应用与测试均通过 Flyway 的 `classpath:db/migration` 加载，构建时随 Start 模块资源进入 JAR。
- 新增迁移使用 `V{版本号}__{描述}.sql`，版本不得重复。已经执行的迁移不修改内容、重命名或重新编号；后续结构与数据变更使用新版本脚本。
- 数据库变更通过版本化脚本维护。开发或测试专用初始化数据由相应环境管理，避免随正式迁移加载。
- 验证需区分资源打包与真实数据库迁移；检查包内脚本不能代替空库初始化、已有库迁移及 Flyway 校验。
- 1.3.0 客户 V2 会重命名审计时间列并新增版本，必须停止旧实例及写流量后升级。迁移前按[数据一致性设计](../active/1.3.0/data-consistency/design.md#数据模型与迁移b1b3)比较实际结构与 V1 预期 DDL，结构漂移立即停止；Flyway validate 不能代替结构比对。迁移/恢复和运行验收按[人工步骤](../active/1.3.0/data-consistency/plan.md#t5专用环境人工迁移并发与消费验收)执行，未验收时不记为数据库可用。

### 数据库结构参考

在仓库根目录使用 Python 3 运行以下命令。生成器从 Start 模块的 Flyway SQL 推导结构，输出[数据库结构参考](../generated/db-schema.md)。

```bash
python3 scripts/export-db-schema.py
python3 scripts/export-db-schema.py --check
```

## 运行时配置

- 日志由 `logging.config=classpath:com/yggdrasil/labs/log/logback/container.xml` 显式选定，默认文本、标准输出，不配置文件日志。消息及异常链使用四组凭据脱敏；路径/IP/User-Agent 等不能视为已全面脱敏，勿新增真实凭据或请求体日志。
- 未显式选择 profile 时默认激活 local。local/dev 应用日志 DEBUG，test 为 INFO，prod 为 WARN；`access.log` 保持 INFO。开启 dev/prod 混合 profile 时，开发 CORS 关闭，日志级别仍依实际配置优先级解析。
- 开发跨域只在 `(local | dev) & !test & !prod` 时启用，默认允许 `http://localhost:5173`，作用于框架固定 `/**`。`127.0.0.1`、其他协议或端口需加入 `mimir.boot.web.cors.allowed-origins` 的完整覆盖列表，示例见 `application-local.yml.example`；不再接受 localhost 任意端口。不要覆盖用户已有 local 文件，先核对其显式设置。
- 对允许的开发 Origin，保留凭据、Content-Disposition 暴露并新增 X-Trace-Id。生产/测试默认不提供开发 CORS 响应头；启用但空白名单或 `*`+凭据为配置错误，不提供宽松 fallback。
- 客户响应头/体及请求处理期日志沿用 Mimir Trace 组件；终态访问日志可能在 MVC 恢复 MDC 后写入，不承诺它含相同 traceId。自动配置、过滤器顺序、真实启动及浏览器读取仍须专用环境验收，详见[设计](../active/1.3.0/mimir-runtime-adoption/design.md)和[人工步骤](../active/1.3.0/mimir-runtime-adoption/plan.md#t4运行验收与说明同步)。

## 按改动验证

### 测试范围

- 项目测试仅包含单元测试、MockMvc standalone 测试与 ArchUnit 架构测试。
- 架构入口为 Start 的 [ArchitectureTest](../../start/src/test/java/io/yggdrasil/labs/midgard/start/ArchitectureTest.java)：Mimir 推荐组合检查业务分层、领域框架隔离和根包直接子包循环，原有五层规则继续保护 Start 访问边界，并校验 `InfraConvertor` 命名、禁止本地 `@RestControllerAdvice`/`@ControllerAdvice`、以及 REST Controller 映射端点统一返回 Mimir `R`。生产扫描排除测试类；[ArchitectureRulesTest](../../start/src/test/java/io/yggdrasil/labs/midgard/start/ArchitectureRulesTest.java) 按显式类列表导入各层 `archfixture` 测试夹具，验证合法依赖和违规诊断，不把夹具加入生产扫描或制品。
- 轻量测试红线与淘汰依赖封堵由 [TestConventionsArchTest](../../start/src/test/java/io/yggdrasil/labs/midgard/start/TestConventionsArchTest.java)（扫描各模块 `target/test-classes`，禁止 `@SpringBootTest` / `@WebMvcTest` / `@DataJpaTest` / `@MybatisTest`）与根 `pom.xml` 的 `maven-enforcer-plugin`（`-Pci` 下传递禁止 `org.testcontainers:*`、`com.h2database:*`、`com.alibaba.cola:*`、`cn.hutool:*`、`com.alibaba:fastjson*`，并禁止直接声明 `com.alibaba.fastjson2:*`）强制保障。
- 编译与依赖卫生：根 `pom.xml` 启用 `-Amapstruct.unmappedTargetPolicy=ERROR`，MapStruct 漏映射字段直接编译失败；`domain`/`app`/`adapter` 在 `verify` 阶段运行 `maven-dependency-plugin:analyze-only` 检查冗余 compile 依赖。
- 仓库卫生：`python3 scripts/check-repo-hygiene.py` 校验 `.github/workflows/*.yml` 中外部 `uses:` 固定 40 位 SHA，以及 `.github/dependabot.yml` 中 `maven` 规则无已淘汰或失配坐标（CI 同构执行）。
- 不新增启动 Spring 上下文、连接真实数据库或访问外部 I/O 的集成测试；不要把此类测试改名后并入 Surefire。
- standalone 与 mock 测试验证其隔离边界内的行为，不能据此声称真实数据库、完整 Spring 装配或外部系统行为已验证。需要这些证据时，作为独立的运行环境验证说明对象与环境，不在项目中新增集成测试。
- 默认 `test`、`verify`、`precheck` 与 `ci` 生命周期无需 Docker，也不需要 `-DskipITs`。

| 改动 | 所需证据 |
| --- | --- |
| 纯文档 | `python3 scripts/check-docs.py` 检查链接和索引，`python3 scripts/export-db-schema.py --check` 检查结构参考，`git diff --check` 检查差异格式；按源码复核能力说明 |
| 局部逻辑 | 相关单元测试、MockMvc standalone 或架构测试及受影响模块检查；明确外部环境行为未由这些测试验证 |
| 接口、持久化或配置 | 对应契约与隔离测试；需真实数据库或完整上下文的结论不能由 mock 替代，作为独立运行环境验证记录 |
| 跨模块或依赖变化 | 受影响模块构建、兼容性及适用回归验证 |

链接检查会报告越出本仓的未登记路径，以及缺少定义的显式 Markdown 引用。当前跨仓目标为同级 Asgard 仓库：检出时校验文件和片段，单仓 CI 缺少该仓库时跳过其链接。在两仓工作区使用 `python3 scripts/check-docs.py --check-siblings` 可要求跨仓引用全部接受校验。

以下 Maven 命令用于已授权的实施与验证。测试生命周期运行单元测试、MockMvc standalone 测试和 ArchUnit 测试，不启动集成测试或依赖 Docker。

```bash
# 单元测试、MockMvc standalone 测试与 ArchUnit 测试
./mvnw -B -ntp test

# 默认生命周期：测试与打包验证，不启用全量质量检查
./mvnw -B -ntp verify

# 本地全量质量预检：测试、覆盖率、格式及 PMD/CPD
./mvnw -B -ntp -Pprecheck clean verify

# CI 同一门禁，另启用 Enforcer；不要求 Docker 或 GPG 私钥
./mvnw -B -ntp -Pci clean verify

# 仅在需要时显式修改格式，随后复核差异
./mvnw -B -ntp spotless:apply
```

正常生命周期中的 Spotless 只检查格式，不会自动修改源码；`spotless:apply` 仅由开发者显式执行。全量质量检查由 `precheck` 和 `ci` profile 启用，`ci` 额外运行 Enforcer；GPG 签名默认跳过。命令是否通过及实际覆盖范围，以本轮报告为准。测试通过不构成真实数据库迁移、完整 Spring 上下文或外部系统行为的验证证据。

## 交付

先汇报实际改动范围、行为变化、验证结果和未覆盖项，区分工作区改动、本地提交、远端 CI 与发布状态。版本内交付的最终结果写入所属 `release.md`；需要单独确认的范围、风险和操作先呈现给用户。日常文档治理直接在会话中说明结果。

同步受影响的规范、使用说明和索引，并按[技术债流转](../standards/documentation-governance.md#技术债流转)处理遗留项。验证通过和文档登记本身不产生操作授权；提交、推送、合并或关闭 PR、发布及归档分别核对明确指令。已有明确授权的当前动作无需重复确认，未获提交授权时保持改动未提交。
