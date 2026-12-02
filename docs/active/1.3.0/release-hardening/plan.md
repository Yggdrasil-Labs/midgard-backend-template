# 发布流程加固实施计划

**归属版本**：1.3.0

**需求**：release-hardening

**依据**：[Spec](spec.md)、[Design](design.md)、[版本记录](../release.md)

## 目标与实施边界

完成 TD-007 构建secret接入与 TD-008 版本/并发保护。设计中的 settings、normalize/decide 接口及判定顺序为实施契约，不能用模板字段齐全代替实际运行验收。本 Plan 是静态输入，进度与最终证据集中在 release.md。

本轮文档不授权代码实施。后续获准实施后可以完成本地代码、单元/静态验证及相关自查；外部 fork、push、tag、workflow dispatch、Release 与镜像推送仍须明确外部操作授权。缺少环境不以 mock 或源码判断关闭 TD。

## 任务依赖

T1 构建凭据接口和 T2 版本策略为不同文件职责，可独立实现；T3 Release 编排依赖两者，T4 文档与本地验收依赖T3，T5 专用环境/fork验收依赖T4及实际环境授权。T3改Dockerfile调用接口时以T1为准，不并行修改共享文件。

### T1：临时 settings 与容器secret

**文件**：

- Create `.github/scripts/maven_settings.py` — 临时配置生成CLI，供 Actions 生成配置；验证用例只在临时目录使用，不作为最终仓库文件保留。
- Modify `Dockerfile` — 删除认证ARG和普通settings生成；现有三次Maven RUN逐一挂required secret并显式-s；repository cache使用新显式id `midgard-maven-secret-v1`，供后续单独验收。
- Modify `.dockerignore` — 排除常见settings/凭据目录及新增验证产物，避免COPY旁路；真实临时settings始终在context外。

**验收**：按Design接口验证XML转义、HTTP_PROXY 和 HTTPS_PROXY 传入 HTTP 代理，以及拒绝 HTTPS 代理地址、路径空格、缺凭据/不可读配置/无效代理、失败清理；核对 README 的 Docker 命令通过 secret 文件传入配置。临时验证不启动Docker或Spring。Dockerfile每个Maven RUN覆盖secret，不能靠首个RUN持久化配置。

### T2：纯版本策略与回归

**文件**：Create `.github/scripts/release_policy.py`；版本策略验证用例仅在临时目录使用。

**验收**：

- normalize/decide CLI字段、类型及非零错误与Design一致；纯计算不自行调用网络或Git。
- 按Spec覆盖合法/非法版本、advance/retry/historical、更高latest阻止、absent与读取失败的区别，以及数字比较1.9.9/1.10.0。无新增外部包。
- 用失败断言验证旧的无条件patch回写不能满足案例，再接入实际策略；不把异常环境初始化当作Red。

### T3：Release接线与安全推进

**文件**：Modify `.github/workflows/release.yml`；Create `.github/scripts/release.sh` — 由固定control SHA调用现有gh/Git/Docker命令编排，纯XML/版本逻辑仍用标准库；CLI进程替身验证失败停止与幂等，不新增Python HTTP客户端。

**行为**：

- prepare使用env解析版本并固定source_sha；校验tag存在、main祖先关系，去掉HEAD fallback；独立固定control_sha并checkout可信helper/Dockerfile。启动各发布写入阶段前复核tag；发现移动停止后续阶段，已在途产物保留固定SHA和失败摘要，不声称可原子撤销。
- 顶层固定并发组、queue:max、cancel-in-progress:false；保留已有push-tag/manual输入及skip_docker语义，新增手动入口来源main检查。
- build-release仅归档固定源码并在隔离Docker容器内执行候选Maven；packages:read凭据以临时只读settings挂载，容器不接收宿主Actions令牌/缓存端点、Git/home/Docker socket或共享Maven缓存，结束销毁。使用实际调用的release-build.sh和纯文件helper release_files.py；按设计保留完整CI门禁及原提交历史兼容门禁。
- 宿主只复制无链接的普通JAR/XML；以同次artifact ID及SHA-256将唯一可执行JAR交给publish，复核后使用可信Dockerfile的release阶段组装镜像。发布写权限job不执行候选Maven、不读取Maven配置；默认本地多阶段入口仍保留required BuildKit secret。镜像GHA缓存切换release-runtime-v2，Docker actions六处固定官方提交SHA。
- 镜像发布只推版本tag并输出digest、版本与源码SHA标签；GitHub版本Release先读取Latest身份，仅目标本来就是Latest时传true保留，其他false；404以外的读取失败不继续。共享推进job依赖版本Release成功和镜像success/skipped，显式处理always/needs跳过语义。
- 读取main唯一revision与可信latest版本后调用实际decide，normal push只改根POM；移除自动rebase/pull fallback。推送失败即停止；成功/无需更新后在latest写入前重新读取并判定。
- skip_docker不读写Docker latest、不变更GitHub Latest标记；重复执行不再提交相同main版本；历史重发只处理版本专属产物。所有未知远端状态失败关闭而不是当不存在。

**验收**：解析YAML、运行actionlint及抽取shell的bash -n；逐项断言job依赖、权限、字段来源、固定group和secret覆盖，包含候选容器的挂载/环境、只读权限、清理、普通文件边界及同次JAR身份传递。用远端响应夹具验证状态解析和是否执行写入的选择，纯测试不访问GitHub/GHCR，不冒充fork验收。不触发release-please/create-tag工作流，也不修改分支保护。

### T4：本地验证与开发说明

**文件**：

- Modify `README.md` — 说明本地 Docker BuildKit 命令及外部 Maven settings 的路径和用途。
- Modify `.github/Workflow.md` — 发布队列、可信控制/历史tag入口、版本决策、失败恢复和skip_docker说明；不重复复制完整策略实现。
- Modify `docs/active/1.3.0/release.md`、`docs/active/tech-debt-tracker.md` — 按实际证据记录已实现、本地验证及待专用环境验收，TD未满足条件不关闭。

**验证**：

- `bash -n .github/scripts/release.sh`、Python语法、纯策略CLI、YAML/链接/锚点和`git diff --check`；专项验证及夹具仅放临时目录，不保留测试脚本或过程报告。
- 核对源码无Token ARG、认证回显或不带secret的Maven RUN。原应用代码与POM依赖不改；本批只改变发布/构建路径，Java全套门禁按实际受影响范围选择，不为形式重复运行与发布验收无关的测试。
- 独立审查必须覆盖凭据上下文/层/cache、旧tag控制来源、版本策略、job跳过语义、共享状态竞争和失败恢复；确认的findings修复后复核。

### T5：专用环境与fork演练

**文件**：仅将最终结果追加到已有release记录和TD条目；标记、导出镜像/缓存、临时脚本与原始日志保存在专用临时目录，不提交。

**前置**：明确目标Docker环境、fork仓库/包命名空间、远端写权限及短效依赖凭据。用户未明确授权时先完成T1-T4可检查产物，再就具体fork/tag/镜像操作请求授权；不擅自创建fork、启动Desktop或触发生产Release。

**验收矩阵**：

| 场景 | 必须检查的结果 |
| --- | --- |
| secret冷/热构建 | 使用唯一非真实标记settings，构建成功；所有Maven阶段可读配置；日志、builder/运行镜像层、config/history/provenance、mode=max导出cache、独立repository cache mount及runner repository上传前内容解压后标记出现0次 |
| GitHub Packages访问 | 独立以短效凭据完成实际认证解析；日志只记录成功，不输出/保存凭据，不能用公共Central命中代替认证证据 |
| 首发/新版 | fork main=1.3.0，R=1.3.0→main=1.3.1-SNAPSHOT，Docker/GitHub latest指向1.3.0；源码SHA、版本镜像digest正确 |
| 历史tag | 在fork构造可由可信Dockerfile打包的历史源码，tag保留旧ARG Dockerfile；main/latest=1.4.0-SNAPSHOT/1.4.0，R=1.2.0→版本发布成功、共享状态不变，使用可信控制Dockerfile而非旧ARG路径 |
| 不兼容历史tag | 单独构造缺exec产物的历史fixture（并核对真实v1.2.0现有构建事实）；构建安全失败、无后续发布写入，不将其记为成功重发 |
| 重复/部分恢复 | main已为N时不新增提交；更新当前GitHub Latest的Release保持原身份（含skip_docker）；main已推但latest失败后重跑可补齐；latest高于R不得覆盖 |
| 并发乱序 | 两个不同版本触发均保留记录并串行；无论进入顺序，main与latest不倒退；记录queue等待和job结果 |
| skip_docker/失败 | 跳过Docker仍可完成版本Release和安全main推进，不写两个latest；缺tag/移动tag/坏main/未知latest/非快进推送分别失败，无fallback/强推 |

层/cache检查需覆盖压缩blob解压内容及嵌套归档，不只搜索导出包表面。cache mount不属于普通镜像层，GHA导出也不能替代其验收：冷/热构建后在同一专用builder以相同cache id、不带secret的只读挂载检查步骤导出repository内容到临时产物，扫描标记为0；Release候选Maven无runner repository缓存上传，另验证容器不可访问宿主凭据/Actions缓存端点，候选退出后/tmp缓存销毁；本地builder cache mount检查仍单独记录。使用干净的专用builder与全新scope，禁止清理用户现有缓存。标记配置可通过无认证的专用依赖夹具验证读取，真实认证单独验证，避免把无效Token造成的失败记成泄露验收通过。

TD-007仅在secret全部消费路径、成功解析和各检查面0标记均有证据后关闭；TD-008仅在新版、旧tag、重复、并发和失败恢复的fork实测满足Spec后关闭。远端不可用则保留明确待验收，不以本地单测替代。

## 决策边界

允许实现者选择私有函数组织、测试夹具名和在既定CLI契约内的安全错误提示。改变版本推进判定、取消旧版重发/skip_docker、增加环境/依赖安装、创建通用发布框架、改变基础镜像或全局权限、修改历史tag或清理旧缓存均先重新对齐。提交、推送、发布与归档各自需要明确授权。
