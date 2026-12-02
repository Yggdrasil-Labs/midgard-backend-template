# 发布流程加固需求约定

**归属版本**：1.3.0

**需求**：release-hardening

**关联**：[版本记录](../release.md)、[设计](design.md)、[实施计划](plan.md)、[TD-007](../../tech-debt-tracker.md#td-007构建凭据写入-builder-层及缓存风险)、[TD-008](../../tech-debt-tracker.md#td-008旧版本重发可能倒退-main-版本及-latest-镜像)

## 目标与边界

保持现有正式版本与 GHCR 发布入口，消除构建凭据随层和缓存留存的路径，防止历史版本重发或并发执行使共享版本状态倒退。适用于升级后的 Release 流程；历史 tag 的旧 workflow 重跑不具备新保证，应从已升级 main 的手动入口选择该版本。

本需求不修改应用行为、Mimir/Java/Maven 版本、基础镜像版本或分支保护。仅支持现有正式版用途：三个非负整数版本段；预发布、构建元数据及不明确版本均拒绝，不猜测目标。

## Behavior：构建期认证隔离

### Scenario：带认证构建

Given 调用方提供有效的 Maven 认证配置，依赖服务可访问
When 通过本地 Docker 命令或 Release 执行容器构建
Then 依赖解析和打包成功
And 认证值不出现在构建命令参数、日志、builder/运行镜像层、元数据或新导出缓存中。

### Scenario：代理与多次依赖解析

Given 构建需要代理，且预下载和正式打包均可能请求依赖
When 提供包含代理的认证配置并执行构建
Then 每次依赖解析都能使用该配置，构建结束后配置不进入产物或缓存。

### Scenario：配置缺失或认证失败

Given 配置缺失、不可读或所需认证失败
When 执行构建
Then 失败并报告阶段，不输出认证值，不回退到把凭据写入普通层的路径。

## Behavior：版本 PR 与补 Tag

Release Please 支持从 main 重新生成或更新版本 PR。手工补 Tag 指定已合并的版本 PR，在该合并提交读取版本。同名同提交的 Tag 可用于恢复 Release，同名异提交或创建新 Tag 所需凭据缺失时停止。

## Behavior：发布目标固定

### Scenario：合法版本

Given 版本 1.3.0 对应的 tag 存在且属于 main 历史
When 从已升级的发布控制入口选择 1.3.0 或 v1.3.0
Then 固定该 tag 的提交作为源码，记录源码 SHA 与发布控制 SHA，产物版本为 1.3.0。

### Scenario：历史版本

Given 专用 fork 的 1.2.0 夹具 tag 使用旧构建文件，但源码可由现行构建接口打包，main 已为 1.4.0-SNAPSHOT
When 从已升级 main 的手动入口重发 1.2.0
Then 使用升级后的发布控制与认证路径构建该 tag 的源码
And 可以发布 1.2.0 专属产物，但不更新 main、Docker latest 或 GitHub Latest Release。

### Scenario：不兼容的历史源码

Given 历史 tag 的构建产物接口与现行发布控制不兼容（如不生成所需可执行 JAR）
When 从升级后的 main 选择重发该版本
Then 构建失败并报告兼容性缺口，不修改历史源码或退回旧凭据路径
And 不执行该版本的后续镜像/Release或共享状态写入；该情形不计为成功重发。

### Scenario：无效或漂移的目标

Given 输入不是支持的正式版本、tag 不存在、tag 不在 main 历史或执行中被移动
When 发布流程解析或复核目标
Then 在启动各阶段写入前复核，发现漂移后停止后续写入，不以当前 HEAD 代替缺失 tag，不执行输入携带的命令
And 检查后已在途的构建/推送可能完成，但始终使用固定源码 SHA；记录部分结果，不声称与外部 tag 修改具有原子性。

## Behavior：共享版本状态单调与重复执行

### Scenario：新版本推进

Given 发布版本为 1.3.0，main 为 1.3.0 或 1.2.1-SNAPSHOT，已有 latest 不高于 1.3.0
When 版本构建、镜像发布及版本 Release 创建成功
Then 将 main 推进到 1.3.1-SNAPSHOT，Docker latest 指向本次已构建镜像，并将该 GitHub Release 标为最新。

### Scenario：旧版本不推进

Given main 为 1.4.0-SNAPSHOT，或现有 Docker latest 已为 1.4.0
When 重发 1.2.0
Then main、Docker latest 和 GitHub Latest Release 均保持原值，仅处理 1.2.0 专属发布。

### Scenario：重复执行与部分恢复

Given 1.3.0 已发布且 main 恰为 1.3.1-SNAPSHOT
When 重跑 1.3.0，或恢复上次 main 更新成功但 latest 更新失败的流程
Then 不产生额外 main 版本提交，更新版本 Release 时保留其原有 Latest 身份
And 仅当已有 latest 不高于 1.3.0 时允许补齐 latest；若目标 digest 已一致则不重复写入。

### Scenario：未知状态或并发修改

Given main 版本无法解析、现有 latest 缺少可信版本信息、读取远端失败，或 main 在判定后被其他提交更新
When 流程准备推进共享状态
Then 明确失败，不覆盖未知状态，不强推或自动合并；保留已成功的专属产物以供重跑。

## Behavior：跨版本并发与可恢复失败

### Scenario：两个发布相继运行

Given 1.3.0 与 1.4.0 都触发发布
When 两个运行进入共享发布队列
Then 同时最多一个 Release 运行执行，另一个等待；不主动取消正在进行的发布。

### Scenario：排队顺序与版本顺序不同

Given 1.4.0 先完成，1.3.0 后开始执行
When 后者重新读取 main 与 latest
Then 仍可处理 1.3.0 专属产物，共享版本不倒退。

### Scenario：取消或外部服务失败

Given 构建、Registry、GitHub API 或推送失败，或用户主动取消
When 流程终止
Then 不伪报所有步骤成功，不自动回滚已发布产物；再次执行按同一版本的恢复规则处理，日志给出已完成阶段和失败位置。

## 验收边界

- 凭据标记出现次数必须为 0；不能只检查最终镜像，也不能以日志自动脱敏替代层和缓存检查。
- 版本比较按整数三元组，覆盖 1.9.9 与 1.10.0；不按字符串排序。
- 所有共享写入都服从同一策略；只有专用 fork 的真实执行证据才能关闭 TD-007/008 的运行验收。
- fork 演练及任何 tag、Release、镜像推送须在后续实施中另有明确外部操作授权；方案或本地实现不自动授权发布。
