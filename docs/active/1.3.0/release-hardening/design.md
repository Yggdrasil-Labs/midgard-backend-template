# 发布流程加固设计

**归属版本**：1.3.0

**需求**：release-hardening

**依据**：[需求约定](spec.md)、[实施计划](plan.md)、[版本记录](../release.md)

## 背景与目标

基线为 develop@04a9492。当前 Dockerfile 用 ARG 接收 Token 并写入普通层的 settings；全部三次 Maven RUN 共享 repository 缓存。Release 用 mode=max 导出构建缓存，Docker metadata 无条件生成 latest；update-dev-version 根据所选 tag 覆盖 main，且没有跨版本并发组。上述是静态风险证据，未证明真实泄露或线上倒退。

目标是凭据标记在各检查面出现 0 次，共享状态对最新、历史、重复、乱序和失败恢复场景均符合 Spec。非目标：应用测试扩建、生产运行验收、依赖升级、远端保护配置及不可逆的旧缓存清理。

## 组件与数据流

```mermaid
flowchart TD
    A[已升级 Release workflow] --> Q[仓库级串行队列]
    Q --> C[固定发布控制 SHA]
    Q --> S[校验正式版本并固定 tag SHA]
    C --> M[临时 Maven settings]
    C --> D[可信 Dockerfile 与忽略规则]
    S --> B[源码构建及版本镜像]
    M -->|BuildKit secret| B
    D --> B
    B --> R[创建或更新版本 Release 保留既有 Latest 身份]
    R --> P[重读 main 与 latest 判定]
    P --> U[正常快进推送 main 下一开发版本]
    U --> L[按版本及 digest 条件推进 latest]
```

### 文件归属

按用户2026-12-01明确选择收敛：Python仅承载XML、纯版本/元数据逻辑，远端操作复用gh、Git、Docker；不引入自写HTTP客户端或通用发布框架。

- `Dockerfile`、`.dockerignore` 是容器构建接口的唯一维护源。
- `.github/scripts/maven_settings.py` 只负责临时 settings 生成，供 Release 工作流使用；使用 Python 标准库，不读取用户已有 settings。
- `.github/scripts/release_policy.py` 只负责确定性版本解析与推进决策，供 Release 各阶段复用；不自行联网、提交或执行命令。
- `.github/scripts/release.sh` 只编排现有gh、Git、Docker CLI并调用纯策略，不实现Python HTTP/API客户端。
- 最终交付仅保留构建和发布实际调用的脚本；按用户2026-12-01的明确要求，验证用单测及CLI替身不作为仓库文件保留。历史验证结果集中在版本记录，后续专项验证使用临时目录，不新增通用脚本框架。
- workflow 负责 I/O 和编排；README/Workflow 指南维护调用方式，版本总账保留最终证据。

## 接口契约

### Maven settings（对应认证隔离）

`maven_settings.py --output <绝对路径>`：从环境读取 GITHUB_ACTOR、GITHUB_TOKEN、可选 HTTP_PROXY/HTTPS_PROXY；用 XML 库转义并生成 github server、现有 GitHub Packages repository/profile，保留公共 Central。要求输出位于调用方创建的权限 0700 临时目录，文件权限 0600；凭据不经 CLI 参数或 stdout。退出 0 表示生成成功，非零表示缺凭据、无效代理或写失败，仅输出安全错误。

Release 自动生成的 settings 仅接受无认证的 HTTP 代理地址（显式 host/port、无路径/query/用户口令）；HTTP_PROXY 优先，否则 HTTPS_PROXY；Maven 代理协议为 http，适用于 HTTPS 目标的 CONNECT。本地如需认证代理或复杂代理配置，在传入的完整 settings 文件中配置，不新增隐式兼容解析。

本地直接运行 `docker build`，调用方在构建上下文外准备完整 Maven settings，通过 `--secret` 传入文件路径。

Docker secret ID 固定 `maven_settings`；全部三次 Maven RUN 均使用 `--mount=type=secret,id=maven_settings,required=true` 和 `mvn -s /run/secrets/maven_settings ...`。repository cache 单独挂载，使用新的显式 cache id `midgard-maven-secret-v1`（全部三次RUN一致），settings 不写回 /root/.m2 或 cache。该cache mount与GHA导出层缓存是两种检查对象。移除凭据 ARG、持久 settings 生成及代理回显；不改变本批之外的基础镜像、打包命令和运行行为。代理已进入 settings，不再通过 Docker ENV 持久化；显式自定义 settings 由调用方承担镜像源和代理配置。

Actions 的 build-release 和 publish-docker-image 在各自 runner 的 RUNNER_TEMP 生成配置。build-release 使用 packages:read，先设置正式 revision，再执行与 CI 一致的 `-Pci clean verify`。手工恢复 v1.0.0、v1.1.0、v1.2.0 时，只有 Tag 与工作流记录的原始提交匹配才执行旧版 Spotless 和打包检查。所有候选都须生成唯一的 `start-*-exec.jar`，并在清单主段声明 `Main-Class`，包括勾选 `skip_docker` 的运行。每条 Maven 调用均显式 `-s <临时settings绝对路径>`，不再写入或依赖 runner 的默认 ~/.m2/settings.xml，也不依赖只有配置步骤才有的Token环境。各 job 结束用always清理自己生成的目录，setup-java/Maven缓存仅包含repository，不含settings。容器发布job通过 build-push-action v7 `secret-files: maven_settings=<路径>` 传入；生成步骤、构建步骤以最小 step env 传递所需值。缓存使用全新命名 scope `release-secret-v1`，首次不读旧 scope；本批不删除已有缓存，不声称旧缓存已消毒。settings/helper临时产物不进入上传 artifact、repository cache 或构建上下文；`.dockerignore` 增补常见凭据目录和配置名称的防御性排除，不把它当成任意秘密文件的自动识别器。

### 版本策略（对应目标固定、单调与并发）

`release_policy.py normalize --version <输入>`：允许单个可选 v 前缀和规范三段版本（0 或非零开头数字），输出 JSON `version`、`tag`、`next_revision`。拒绝 SNAPSHOT/预发布/metadata/空白/命令片段。内部用 Python 整数比较，不引入 npm 或额外包。

`release_policy.py decide --version R --main-revision M --latest-version L`：纯计算并输出 JSON `update_main: bool`、`promote_latest: bool`、`next_revision: string`、`reason: string`。L 为正式版本或显式 `absent`；M 为正式版本或同版本格式加 `-SNAPSHOT`。任何无法解析的输入非零，不当作 absent。

令 N=R 的 patch+1-SNAPSHOT，B=去掉 M 的 SNAPSHOT 后缀的三元组。判定顺序：

1. L 存在且 L>R：两项均 false，原因 newer_latest，防止读取到较低 main 后覆盖已发布新版。
2. M 恰为 N：update_main=false，promote_latest=true，原因 retry，允许部分失败补齐且不产生第二次版本提交。
3. R>=B：update_main=true，promote_latest=true，原因 advance。
4. 其余：两项 false，原因 historical。

例：R=1.3.0，M=1.3.0 或 1.2.1-SNAPSHOT → advance；M=1.3.1-SNAPSHOT → retry；M=1.4.0-SNAPSHOT → historical。L=1.4.0 时始终不推进。重复版本专属镜像沿用现有可重建语义，不承诺 digest 永久不变；记录每次输出 digest，latest 使用本次实际 digest。

镜像元数据由`docker buildx imagetools inspect --format '{{json .}}'`读取；纯策略CLI `inspect-latest`从stdin处理JSON，支持单镜像config和不依赖map顺序的多平台config，按os/architecture/variant核对真实平台并校验版本一致性、digest。`validate-digest`提供写入前校验；decide CLI可接收`--github-latest-version`，保留原三参纯函数接口。GitHub访问使用`gh api --include`按明确HTTP状态区分404与失败；Registry只有CLI明确指向目标manifest不存在的错误才编码absent。未识别的客户端错误格式一律安全失败，实际Buildx/GHCR消息需T5核实。

### 目标解析与信任边界

workflow_dispatch 必须从已升级 main 调用；读取 `${{ github.workflow_sha }}` 的控制文件并固定 SHA，独立 checkout 到 control 目录。push 新 tag 时要求该 tag 含本次加固控制；旧 tag 的原 run 重跑仍执行旧 workflow，本方案不能追溯改变它，应手动从升级后的 main 重发。

版本及事件字段通过 env 传入脚本，禁止直接拼入 run shell。prepare 解析 tag 后 `git rev-parse <ref>^{commit}` 固定 source_sha；Tag push 还要核对触发事件提交，排队期间 Tag 移动到其他提交即失败。随后校验 source_sha 是远端 main 祖先；不存在、非祖先或 tag 后续移动即失败，无 HEAD fallback。各构建 checkout source_sha；在启动版本镜像build/push、创建/更新Release、main推送和两个latest推进前分别复核tag仍指向同一提交。已在途build/push不是可原子撤销事务；外部在复核后移动tag时可能已有固定SHA的版本镜像发布，随后检测即失败，停止新阶段并记录部分结果，不重建/切换到新tag提交。所有版本提取、比较与文件操作显式引用变量，不执行输入。

Docker 构建使用控制 SHA 的 Dockerfile 和忽略规则，源码 context 使用 tag SHA。把可信 `.dockerignore` 复制为临时 Dockerfile 相邻的 `Dockerfile.dockerignore`，使用绝对 file 路径；不替换历史源码、POM、应用资源。需认证的历史源码仍属于可信仓库 main 历史；secret mount 不能防御恶意 Maven 插件主动外传，不将它视为代码执行沙箱。老 tag 与现行 Dockerfile 不兼容（如缺少 exec JAR）时明确失败，不暗改历史源码。

### 编排、共享写入与状态读取

- Release 顶层 concurrency 固定仓库内统一 group `release-shared-state`，不包含版本/ref；`cancel-in-progress: false`、`queue: max`。同一 workflow 内无同组嵌套 job 锁，避免自锁。队列不是版本排序器，每个运行取得执行机会后重读状态。
- `publish-docker-image` 仅生成版本 tag，不含 latest；输出 digest，OCI 标签明确记录版本及 source_sha，不能使用手动触发时的 main SHA 冒充源码 SHA。
- `create-github-release` 在构建及可选镜像发布成功后执行。先读取当前 GitHub Latest Release 身份：若目标本来就是 Latest，则显式 `make_latest: true` 保留；其他目标传 false，避免旧版/新建Release自动抢占 Latest。只有明确404才表示尚无Latest，权限/网络错误立即失败。`skip_docker=true` 仍创建/更新版本Release，但不改变既有Latest身份，也不读写Docker latest。
- 将 update-dev-version 改为最终共享状态推进 job，依赖版本 Release 成功以及镜像成功或明确跳过。先读取最新 origin/main SHA与根 POM 唯一 revision，再读取GitHub Latest Release版本和已有Docker latest各可运行平台的 `org.opencontainers.image.version` 标签；忽略 attestation manifest。同一镜像的各平台版本必须相同且可解析；将Docker与GitHub latest中较高的版本作为策略保护值，任一已发布更高版本均不得倒退。只有 Registry 明确 manifest 不存在才传 absent；网络、403、解析失败、平台标签不一致均报错。
- 非 skip_docker 时先调用 decide；skip_docker 时以 L=absent 计算 main，完全跳过 Docker/GitHub latest 推进，保留以后带镜像重跑的恢复能力。
- update_main=true 时以读取的 main SHA 为父提交，仅修改根 revision 为 N，正常推送 main。推送若非快进或权限拒绝立即失败，不自动 rebase/pull/force，不把未成功推送视为已推进。retry/historical 无 main 提交。
- 失败 job 复用原运行的镜像 digest，进入共享推进前先核对 GHCR 版本标签仍指向该 digest；读取失败或已改变时停止。
- main 更新成功或无需更新后，再读取 main 和 Docker latest、重算策略，然后按 digest 促进 latest；若 latest digest 已相同则无写入。最后在允许促进时更新 GitHub Release 的 latest 标记；历史重发从头到尾不改两个 latest。不能从 always() 单独推导成功，必须判定每个上游 job 的结果。
- GitHub Latest Release 的设置按最终促进结论执行；不从 API 的 published_at 或字典序推测版本。若取消或写入失败，允许存在短暂部分完成状态，失败重跑按 retry恢复。main、Registry 和 Release API 没有跨系统事务，不声称原子发布。
- 保证范围是采用该控制入口的 Release 运行。共享组不阻止人工改 tag/镜像、其他 workflow 或 main 正常开发；推送用快进检测 main 竞争，latest 前重读只能检测已发生的变化，不能为不遵守锁的外部写入提供原子保证。禁止静默扩大仓库权限/保护配置来弥补。

## 错误处理与兼容性

失败摘要只包含版本、SHA、digest、阶段与安全 reason；禁止打印 settings/Token、开启 set -x 或将认证放入 URL/输出。凭据生成与文件清理使用 always/trap；不依赖 GitHub 自动掩码作为唯一保护。Release runner 使用 python3 生成配置；不安装工具或修改用户 settings。

Release 权限默认 contents:read；读取依赖需 packages:read，发布镜像需 packages:write，创建 Release/main 回写的 job 才 contents:write。所有 checkout 均不持久化凭据；受控I/O脚本只在Git子进程环境中先清空再设置临时认证头，避免多值Authorization叠加，支持main正常推送而不把认证写入Git配置。保持已有 action 版本，不顺带升级。更新 latest 的 API 可用现有 gh REST；已核对固定 softprops action 的 make_latest 输入支持；同一输入也用于更新既有Release，不能用恒定false覆盖现有Latest身份。不替换 action 库。

## 状态数据与约束

| 数据 | 类型及约束 |
| --- | --- |
| R / main revision / latest version | 正式三段整数、可选main SNAPSHOT后缀；latest缺失以明确absent表示，读取失败不得编码成absent |
| source_sha / control_sha / observed_main_sha | 已解析完整Git提交SHA，固定到一次运行/一次决策；主分支写入以observed_main_sha为父提交 |
| image digest / existing latest digest | Registry返回的sha256摘要，多平台索引不得只记录单个平台摘要 |
| current GitHub Latest身份 | 已存在Release的ID/tag或明确404；更新目标若本来是Latest，保留该身份 |
| 决策输出 | 两个布尔字段、next_revision与稳定reason；只在workflow输出/临时文件中传递，不新增持久发布账本 |

认证标记出现次数为0；同一Release并发组同时执行数不超过1。无新增性能吞吐SLA，不将平台排队时间作为本项可控承诺。

## 备选方案

| 方案 | 取舍 |
| --- | --- |
| 只把 Token 改成 secret 环境变量后继续落盘 | 仍可能把配置写进普通层或缓存，不采用 |
| 删除 GitHub Packages 并只用公共 Central | 无凭据但改变现有仓库兼容与历史重发路径，超出本项 |
| 按 tag 设置并发组 | 不同 tag 仍争用 main/latest，不采用 |
| 所有历史发布直接禁止 | 简单，但取消现有重发能力，不采用 |
| 只检查 main、不检查已有 latest | 部分失败或外部状态漂移时可能覆盖更高镜像，不采用 |

## 验证策略

| 对象 | 验证与通过标准 |
| --- | --- |
| settings接口 | runner各Maven调用显式-s与各job清理/权限静态验证；unittest：XML转义、代理、输入缺失、文件权限、安全错误。核对本地 Docker 命令只传入 secret 文件路径 |
| 版本接口 | unittest 覆盖 Spec 全矩阵、1.9.9/1.10.0、retry/historical/advance及非法输入；不联网/推送 |
| 编排 | YAML解析、actionlint、bash -n；检查 job依赖、固定group/queue、条件、secret-files、控制/源码SHA及skip_docker；工具不支持queue字段时报告工具版本差异，不能直接删策略 |
| 容器层与缓存 | 专用Docker环境，以非真实秘密的唯一标记配置完成冷构建和热缓存构建；检查日志、builder/运行镜像全部层与配置/provenance、mode=max本地导出缓存解压内容，以及同一builder/cache id的repository cache mount内容，命中次数0；runner的Maven repository在上传缓存前也检查；另以短效凭据验证GitHub Packages实际解析，凭据不落验收报告 |
| fork发布 | 获准后依次演练新版、旧tag、重复/部分恢复、两个相反版本排队、skip_docker、tag不存在/移动及main非快进拒绝；比较main SHA/revision、version/latest digest、Release latest标记与job结果 |

当前 WSL 的 docker 指向 Desktop shim，但实际 buildx 调用提示该发行版不可用；actionlint/shellcheck 未发现。未安装工具、启动 Docker 或执行远端演练。实施阶段重新核实，缺少容器或 fork 环境时仅交付本地实现与静态/单元证据，TD-007/008保持开放。

## 官方依据（2026-11-30 已查阅）

- [Docker build secrets](https://docs.docker.com/build/building/secrets/)：secret只在所声明RUN期间可用，不以ARG/ENV传递秘密。
- [build-push-action v7](https://github.com/docker/build-push-action/tree/v7)：文件secret通过secret-files传入。
- [GitHub concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)：queue:max最多100个等待运行，不保证按触发时间执行；不能与cancel-in-progress:true组合。
- [GitHub安全用法](https://docs.github.com/en/actions/reference/security/secure-use)：输入通过中间env传入，限制脚本注入；掩码不保证所有变换后的秘密隐藏。
- [imagetools inspect](https://docs.docker.com/reference/cli/docker/buildx/imagetools/inspect/)、[imagetools create](https://docs.docker.com/reference/cli/docker/buildx/imagetools/create/)：读取平台镜像元数据并以已发布digest更新manifest标签。具体参数及多平台结构在实施前按实际buildx版本核验。

已另核对[固定 action 的输入](https://github.com/softprops/action-gh-release/blob/efb35369e0ad2afab669f228072c1b0d510eae64/action.yml)，支持 make_latest；创建与更新路径都要遵守原有 Latest 身份保护。

[Docker cache mounts](https://docs.docker.com/build/ci/github-actions/cache/#cache-mounts) 说明GHA缓存默认不保留cache mount；因此必须另查持久repository挂载，不能用GHA导出缓存扫描替代。
