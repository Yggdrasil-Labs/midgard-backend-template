# 🤖 自动化工作流与发布机制

本项目采用全自动化的 CI/CD 流程，基于 GitHub Actions 和 Release Please 实现。本文档说明各个工作流的运作逻辑、交互关系及最佳实践。

## 🔄 工作流概览

项目包含以下核心工作流：

| 工作流文件 | 触发条件 | 职责 |
|:---|:---|:---|
| `ci.yml` | Push 到 `main`/`develop`，PR 到 `main` | **持续集成**：通过 `./mvnw -B -ntp -Pci clean verify` 执行单元测试、架构测试、覆盖率、Spotless、PMD/CPD 与 Enforcer；不运行集成测试且无需 Docker；所有 PR（包括 Dependabot）使用同一门禁。同一 PR 或分支有新运行时取消旧 CI。另检查当前文档链接、索引和迁移生成的结构参考。 |
| `release-please.yml` | Push 到 `main`、从 `main` 手动触发 | **发布提案**：分析 Commit 信息，自动更新 `CHANGELOG.md`、`.release-please-manifest.json` 和 `pom.xml`（release 版本），生成 Pull Request。 |
| `create-tag.yml` | Release Please 工作流完成后（检测到 Release PR 已合并）、或手动触发 | **版本打标**：从已合并版本 PR 的提交读取版本，使用 `RELEASE_TOKEN` (PAT) 创建并推送 Git Tag（如 `v1.0.0`）。 |
| `release.yml` | Tag 推送 `v*`、或手动触发（可填版本号、可选跳过 Docker） | **正式发布**：固定候选源码 → 隔离容器内完整质量门禁及打包 → 同次运行 JAR 传递 → **发布 Docker 镜像 (GHCR)** → 创建 GitHub Release → **按策略推进下个快照版本与latest**。 |
| `sync-labels.yml` | 手动触发 | **标签同步**：调用组织级可复用工作流，同步 GitHub Issue/PR 的标签配置。 |

## 🧩 自动化发布闭环逻辑

本项目实现了从代码合并到版本发布的完整闭环，无需人工干预版本号和 Tag。

```mermaid
flowchart TD
    %% 角色与触发源
    Dev["👨‍💻 开发者"]
    MainBranch["Branch: main"]
    
    %% 阶段 1: CI 与 发布提案
    Dev -->|Push/Merge| MainBranch
    MainBranch -->|Trigger| CI["🛠️ CI Workflow"]
    MainBranch -->|Trigger| RP["🤖 Release Please Workflow"]
    
    %% 阶段 2: Release PR
    RP -->|Analyze Commits| PRP["📝 Release PR<br/>(chore: release v1.0.0)"]
    PRP -.->|等待合并| MergePR["🔀 Merge Release PR"]
    
    %% 阶段 3: 打 Tag
    MergePR -->|Trigger| CT["🏷️ Create Tag Workflow"]
    CT -->|Extract Version| Tag["Push Tag: v1.0.0"]
    
    %% 阶段 4: 正式发布
    Tag -->|Trigger| Rel["🚀 Release Workflow"]
    
    subgraph ReleaseSteps ["Release Workflow 内部步骤"]
        Verify["固定候选源码及版本"] --> Build["Maven 门禁及打包"]
        Build --> Docker["发布 Docker 镜像<br/>(GHCR)"]
        Docker --> GHRel["创建 GitHub Release<br/>版本说明"]
        GHRel --> Bump["计算下个版本<br/>1.0.1-SNAPSHOT"]
    end
    
    Rel --> Verify
    
    %% 阶段 5: 闭环
    Bump -->|Push| MainBranch
    
    style RP fill:#e3f2fd,stroke:#1565c0
    style PRP fill:#fff9c4,stroke:#fbc02d
    style CT fill:#e8f5e9,stroke:#2e7d32
    style Rel fill:#f3e5f5,stroke:#7b1fa2
    style ReleaseSteps fill:#f5f5f5,stroke:#9e9e9e,stroke-dasharray: 5 5
```

### 详细流转过程

1.  **提交代码**：开发者遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范提交代码。
2.  **生成提案**：`release-please` 机器人分析 commit 记录。
    *   如果有 `feat` 提交，建议升级 Minor 版本 (1.0.0 -> 1.1.0)。
    *   如果有 `fix` 提交，建议升级 Patch 版本 (1.0.0 -> 1.0.1)。
    *   机器人创建一个 Release PR，包含：
        *   更新后的 `CHANGELOG.md`
        *   更新后的 `.github/.release-please-manifest.json`
        *   **更新后的 `pom.xml`（从 SNAPSHOT 改为正式版）**
3.  **合并发布**：维护者 Review 并合并 Release PR。
4.  **自动打标**：`create-tag` 在 Release Please 工作流完成后运行，若检测到本次为 Release PR 合并，则从该 PR 对应的合并提交读取版本，使用 `RELEASE_TOKEN` (PAT) 创建并推送 Git Tag。手工补 Tag 时填写已合并的版本 PR 编号。
    *   *注意：必须使用 PAT 推送 Tag 才能触发后续的 Release 工作流。*
5.  **构建与发布**：`release` 工作流被 Tag 触发（或手动触发并指定版本号）：
    *   先设置正式 revision，再运行 `-Pci clean verify`，由 Maven 生命周期执行 Flatten、测试和质量检查。手工恢复 v1.0.0、v1.1.0、v1.2.0 时，只有 Tag 与工作流记录的原始提交匹配才执行旧版 Spotless 和打包检查。所有候选都须生成唯一的 `start-*-exec.jar`，并在清单主段声明 `Main-Class`，包括勾选 `skip_docker` 的运行。
    *   普通 CI 与发布构建都上传本轮已生成的 Surefire、JaCoCo 和 PMD/CPD XML，保留 7 天。
    *   将通过门禁的唯一可执行 JAR 以同次运行 artifact ID 和 SHA-256 固定。发布 job 复核后用可信 Dockerfile 的 `release` 阶段组装并推送 amd64/arm64 镜像，不重复执行候选 Maven。
    *   创建或更新 GitHub Release 的版本说明与元信息。
6.  **迭代闭环**：版本产物成功后重读 main 与两个 latest，仅按单调策略推进下一 SNAPSHOT（如 `1.0.1-SNAPSHOT`），正常快进推送 main 后再促进 latest；旧版重发不覆盖共享状态，重复执行不新增相同版本提交。

## 发布加固的执行边界

- 所有采用新入口的 Release 共用 `release-shared-state` 并发组，`queue: max` 串行等待，`cancel-in-progress: false`。队列不保证按版本排序，每次实际运行都重读共享状态。
- prepare将正式版本、tag源码SHA和发布控制SHA分别固定。Tag push 首次解析即核对事件提交，排队期间 Tag 改指其他提交会停止发布。手动调用只允许从已升级main执行，宿主只检出固定control及受控更新的main；候选源码以固定SHA归档为数据展开，拒绝链接和越界路径。旧run重跑不会追溯升级旧workflow。缺tag、非main祖先、tag移动或不兼容的历史产物接口明确失败，不回退HEAD、不暗改历史源码。
- 候选 Maven 仅在 `packages:read` job 的独立容器内运行，显式 `-s` 挂载0700临时目录内的0600只读settings，结束清理。容器不接收宿主Git、home、Docker socket、Actions令牌或缓存端点，不挂载共享Maven缓存；根文件系统只读、丢弃capabilities，HOME/JVM user.home和Maven目录均位于容器/tmp（显式exec以执行wrapper下载的Maven），随容器销毁。宿主不执行候选wrapper/插件/测试；容器stdout暂时禁用workflow命令。
- 宿主只收集路径各层无链接的普通JAR/XML；JAR检查清单主段Main-Class，发布job按本次artifact ID下载并复核SHA-256。`Dockerfile --target release`只复制该JAR，写权限job不执行候选Maven、不读取Maven凭据，GHA镜像缓存使用新scope `release-runtime-v2`。本地默认多阶段构建仍使用三次required Maven secret挂载；不声称旧缓存已清理。
- 镜像先只发布版本tag。Release创建/更新先保留现有Latest身份，随后在允许推进时按本次镜像digest促进Docker latest及GitHub Latest；main与任一latest已有更高版本均阻止旧版覆盖。main恰为本次下一patch SNAPSHOT可幂等补齐失败阶段。
- `skip_docker=true`可完成版本Release和安全main推进，但不读写Docker latest、不新增GitHub Latest促进；若目标Release原本是Latest则保留身份。
- main回写只改根revision并正常push，非快进或权限错误即停止，不自动rebase/pull/force。Registry只有明确manifest不存在才视为absent；其他读取/解析错误失败，不能把网络或403当空状态。
- main、镜像Registry、GitHub Release没有跨服务事务。失败或取消后可能存在部分完成产物，再次执行按同一版本恢复；外部不遵守并发组的写入不享受原子保护。每个写阶段前复核tag与状态，已在途推送无法保证撤销。

仓库仅保留构建与发布实际调用的脚本；专项回归脚本放临时目录。真实容器隔离、GitHub Packages认证、Docker层/缓存及fork发布/乱序竞争仍须专用环境验收。当前能力与剩余验收见[版本记录](../docs/active/1.3.0/release.md)，详细契约见[发布加固设计](../docs/active/1.3.0/release-hardening/design.md)。

## ✅ 最佳实践

### 1. 提交规范 (Commit Convention)

这是自动化发布的基石。请务必遵循以下格式：

*   `feat: allow provided config object to extend other configs` -> **Minor**
*   `fix: array parsing issue when multiple spaces were contained in string` -> **Patch**
*   `perf: remove O(N) duplication search in initialization` -> **Patch**
*   `docs: correct spelling of CHANGELOG` -> **No Release**
*   `chore: bump deps` -> **No Release**
*   **Breaking Change**:
    ```text
    feat: rewrite API authentication
    
    BREAKING CHANGE: The token parameter is now required in the header.
    ```
    -> **Major**

### 2. Token 配置

为了让工作流能够相互触发（Chain Reaction），需要配置 Personal Access Token (PAT)。

*   **Secret Name**: `RELEASE_TOKEN`
*   **Permissions**: `repo` (Full control of private repositories) 或 `public_repo`
*   **原因**: GitHub 默认的 `GITHUB_TOKEN` 推送的代码或 Tag **不会** 触发其他 Workflow，以防止无限递归。使用 PAT 可以绕过此限制。

### 3. Maven 版本管理

本项目使用 `${revision}` 占位符管理版本，配合 `flatten-maven-plugin` 使用。

配置位于 `pom.xml` 和 `.github/release-please-config.json` 中。
`release-please` 通过 XPath `//*[local-name()='project']/*[local-name()='properties']/*[local-name()='revision']` 自动更新版本号。

*   **开发期**：`revision` 保持为 `x.y.z-SNAPSHOT`。
*   **发布期**：CI 脚本会动态将其修改为 `x.y.z` 并通过构建生命周期执行 Flatten，确保发布到仓库的 POM 文件中不包含动态变量。

### 4. 处理发布故障

先在仓库的 Actions 页核对失败的 job、版本 PR 编号、Tag 和已完成的写入。以下示例从仓库目录执行，将 `81`、`1.3.0`、`123456789` 分别换为实际 PR 编号、版本和运行 ID。

| 现场状态 | 恢复方式 |
| --- | --- |
| 应生成的版本 PR 没出现，或 Release Please 报错 | 查看失败步骤，修正配置或权限后运行 `gh workflow run release-please.yml --ref main`。确认版本 PR 内容后由维护者合并。 |
| 版本 PR 已合并，Tag 缺失 | 配好具有本仓库内容写权限的 `RELEASE_TOKEN`，执行 `gh workflow run create-tag.yml --ref main -f release_pr=81`。输入原发布 PR，即使 main 已有新提交也使用原合并提交。 |
| Tag 已存在，Release 没启动 | 将远端 Tag 剥离后的提交与该版本 PR 的合并 SHA 核对。相符时执行 `gh workflow run release.yml --ref main -f version=1.3.0`。同名异提交需维护者核查来源，保留原 Tag 和已发布制品。 |
| 运行途中发生临时网络、认证或服务故障 | 用 `gh run view 123456789 --log-failed` 定位 job，恢复依赖或权限后用 `gh run rerun 123456789 --failed` 重试失败的 job 及其依赖方。若镜像任务所需的 JAR 已过 7 天保留期或已被删除，从 main 对原 Tag 发起新 Release，以重新构建并验证 JAR。运行已取消或超过可重跑期限时也使用该入口。 |
| 版本镜像已推送，GitHub Release 或 main/latest 更新失败 | 优先在原运行重试失败 job，复用成功的版本镜像 digest。若 main 已推进到下一 patch 的 SNAPSHOT，重试会复核状态并补齐 latest。遇到版本镜像 digest 改变，先核对同版本最近一次发布记录；从已推送当前 digest 的那次运行恢复。 |
| 故障在发布工作流或控制脚本 | 修复合入 main 后，从 main 为原版本发起新 Release。新运行会重新验证 Tag 源码，默认重新构建并推送版本镜像，digest 可能改变。保留前一次运行的版本、源码 SHA 和 digest 以便比对。 |
| 故障在 Tag 内的应用代码、POM 或构建产物 | 在新提交修复，用新的版本 PR 和 Tag 发布；原 Tag 始终指向原候选。 |

`skip_docker=true` 用于有意仅处理版本 Release 和 main 的场景。恢复 Docker 镜像或任一 latest 时使用默认值 `false`。各阶段的关闭条件见上文「发布加固的执行边界」。
