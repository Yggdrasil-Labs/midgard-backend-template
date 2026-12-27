# Changelog

## [1.3.0](https://github.com/Yggdrasil-Labs/midgard-backend-template/compare/v1.2.0...v1.3.0) (2026-12-27)


### ✨ Features

* **adapter:** 添加全局异常处理和统一错误响应格式 ([85d53c0](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/85d53c0637111fc7fd9310979ec60f90b71572c6))
* **contract:** 统一客户接口的R响应与错误契约 ([56a8716](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/56a8716ed5b9da1067a6f7c9a50517d2000a3c19))
* **customer:** 实现版本并发控制与审计分页 ([7ec180b](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/7ec180bf5c0da0ed84982d38492341cdbc817158))
* **customer:** 添加 Customer CRUD 示例聚合，展示完整 COLA 对象流 ([545b583](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/545b583c8811dce9ed5f5e597716de62910733d5))
* **customer:** 添加列表搜索过滤功能及工程基础设施 ([2c64ecf](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/2c64ecf0f88034e93f520d52d1e28a5383aa8963))
* **domain:** 补充 Customer 领域单测与文档同步 ([bcf8972](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/bcf897230501a48e7521f86c871bdb18a8478ffc))
* **flyway:** 集成 Flyway 自动数据库迁移 ([01ac7e8](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/01ac7e8e28eccd0dc7e9cc7889c92ba0a8016700))
* **openapi:** 集成 springdoc 自动生成 API 文档 ([edd3d9d](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/edd3d9de0ad1df737048b7c820aa2b90f05f7978))
* 升级 Mimir 2.4.0，统一客户契约、并发控制与运行配置 ([#106](https://github.com/Yggdrasil-Labs/midgard-backend-template/issues/106)) ([5475b18](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/5475b1867fd2a7514fb9cc9e1181e35fc771676c))


### 🐛 Bug Fixes

* **adapter:** import bind exception ([e525ef5](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/e525ef5b28d0ae9f0ad4bce0c08faa3de675e9ef))
* **archunit:** 添加 Start 层定义，正确反映 ARCHITECTURE.md 分层约束 ([01b5761](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/01b5761733c12932dbcb0da0e34a07e415970035))
* **ci:** 升级 Mimir Boot 并修复契约模块打包 ([66a6bf3](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/66a6bf367f45192abf96df9f9980c7deef9bc764))
* **customer:** 修复剩余 P1 问题 ([eae4ad9](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/eae4ad9311f3393e1fc19fc5df6ff54f3be54046))
* **customer:** 修复审查发现的 P1 问题 ([9457e55](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/9457e55e631c828079695b02690751248423c454))
* **customer:** 修复深度审查 P0/P1 问题 ([c79564a](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/c79564a465b5720d28cc097cb3b25b964114470d))
* **customer:** 修复邮箱大小写变更误判并明确字段映射边界 ([#111](https://github.com/Yggdrasil-Labs/midgard-backend-template/issues/111)) ([d77c1fc](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/d77c1fc46bb6fc9228d75ddee3bddea28688935c))
* **customer:** 更新邮箱查重时排除当前客户 ([fb7bc17](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/fb7bc17e970a1d86039024046d5f669f473ca4d7))
* **infra:** 修正 AutoMybatis 包名和生成的 Mapper 类名引用 ([685bd38](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/685bd38a9cea1589baa030488ab985aac058c81b))
* **openapi:** springdoc 降级到 2.6.0 兼容 Spring Boot 3.3 ([8355025](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/835502552825cd4bfe435ac5b1d16ed3c88b7a1a))
* **openapi:** 暂时移除 springdoc（2.8.x 与 Spring Framework 6.1 不兼容） ([f9b66b7](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/f9b66b7297040ead313d2f5e2551caf3742090c9))
* **start:** 允许 bean 覆盖解决与 mimir-boot ExceptionAutoConfiguration 冲突 ([8bacaed](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/8bacaed226298c69baf997244dcabb356da3430e))
* **start:** 添加 @MapperScan 扫描 AutoMybatis 生成的 Mapper ([0d41a5b](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/0d41a5bc264e67e8fb1149c79658f345f881fea0))
* **start:** 添加 actuator 依赖、配置 server.port 并提供本地开发引导 ([7084052](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/7084052b8fa4047699a8f14fcde87b9434b7db2a))
* **start:** 防止本地数据库配置进入发布包 ([5dea59d](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/5dea59d49677b1f718c4f879350789d9398f5bec))


### 📝 Documentation

* **contract:** 明确客户R契约统一方案与实施边界 ([f5e1ebc](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/f5e1ebc1785b7d4b8a12d9cfab8812e26d98212e))
* **customer:** 同步数据一致性契约与验收记录 ([5246d96](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/5246d96c50f73f46a1c43401f3a8703aea8c4904))
* **discipline:** 完善后端文件约束与项目纪律 ([c89434c](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/c89434c937e82d1013b757dc1b71e2da822a736b))
* **governance:** 修正前端错误契约债的交叉引用 ([aa31df9](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/aa31df97d51297a50a93241443fcc78b6719b080))
* **governance:** 规范后端版本化文档与协作流程 ([d94c311](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/d94c3117cdbda119b0abb5bebd2dfa211f3eefe1))
* **harness:** 迁移文档体系到 harness-docs 最佳实践标准 ([c231814](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/c2318141018664ee8f11c0dc28ca81cbea71a50a))
* **packages:** 清理过时 COLA/Spring 注入/旧响应包说明并消除 Javadoc 告警 ([150d06d](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/150d06d311497f010e2fadad90b67697b195c70c))
* **planning:** 完善后端1.3.0规划与升级门禁方案 ([b40f191](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/b40f19169c653c4b0ab3070f0245916caae3f728))
* **planning:** 明确客户数据一致性方案与验收边界 ([9120bca](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/9120bcab89e2684287617cfbd3f33187dcfe240b))
* **planning:** 明确运行时接入方案与验收边界 ([1bdfeb5](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/1bdfeb506d6df62c75070671b190e15aba1edc47))
* **project:** 对齐后端架构契约与版本台账 ([d1f2004](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/d1f2004290aef439c7c2d497ceeb454515e1df45))
* **quality:** 同步门禁用法与实施验收记录 ([279640e](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/279640ebfdb475e984395f0df986b989f0217ec4))
* **release:** 补充后端 1.3.0 迁移说明与验收记录 ([8b0a73f](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/8b0a73fb438ca195b2dc56cc86cbbedb83583e1e))
* **runtime:** 同步运行时用法与验收记录 ([af03830](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/af03830b7ff9feda9fb6232373528054bf7e4631))
* **schema:** 从 Flyway 迁移离线生成数据库结构参考 ([39e3c56](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/39e3c56bed535fa595172aef2ba46b9dba0103e5))
* **tech-debt:** 梳理并登记后端技术债 ([cc4288e](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/cc4288e05497438d758d71cfce7003ff1e0f2a5a))
* 文档质量优化与结构治理 ([f14539c](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/f14539c27db3ed38088b306267ef735df176830a))
* 更新文档结构，添加架构、设计、计划和质量评分指南 ([1357c00](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/1357c00b8a89ffe2cdb6116befc77f7a07cd34f6))


### ♻️ Code Refactoring

* **adapter:** Controller 返回值使用 COLA Response 包装 ([f432d49](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/f432d49bfb1364b2b1d57f1ea23e4892aec699d5))
* **backend:** 清理冗余依赖配置、补齐架构与质量门禁并同步 Actions 升级 ([#117](https://github.com/Yggdrasil-Labs/midgard-backend-template/issues/117)) ([4043e85](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/4043e85a771feb305d022667084a4da50b310008))
* **config:** 移除 application-dev.yml 中与主配置重复的日志级别 ([1ef48b2](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/1ef48b272e0b322d0d164ae73fdedf2ebeadc0ad))
* **customer:** 明确客户创建和更新的字段映射边界 ([c99d8b7](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/c99d8b717f89b8c7a14484ab522799d89a86de28))
* **domain:** 用原生空白判断替代 StringUtils 并移除 commons-lang3 ([1d1ce3b](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/1d1ce3bc6cb5f5dd922c61faecfc2efb45beb093))
* **quality:** 整理质量规则问题并补齐回归测试 ([eeb2936](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/eeb2936f146f9900a134d0a7faf428ee84372e71))
* **runtime:** 统一Mimir日志跨域与组件配置 ([5065183](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/506518362ff301f26ff97645b136daa1b7295147))
* **test:** 移除集成测试并统一轻量测试约定 ([292d378](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/292d3784e08f740667da031bf8c7af4ae56d3ded))


### ✅ Tests

* **architecture:** 接入Mimir架构规则并补齐回归验证 ([04a9492](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/04a9492c000333f43dbfb241510d68daaf0471fa))
* **architecture:** 新增 InfraConvertor 命名、禁本地 Advice 与统一返回 R 的 ArchUnit 门禁 ([9a9cfd6](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/9a9cfd661b44e2b5cc129f6c07265022f21a7cad))
* **architecture:** 新增轻量测试红线 ArchUnit 门禁与负例夹具 ([410d4a1](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/410d4a1f4eb313d127cae4708cc463cd46d5ea4c))
* **contract:** 对齐客户邮箱共享边界矩阵并完善门禁映射文档 ([805fbe8](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/805fbe8b63c9713f619dd994fc0a7a814cb066b9))
* **customer:** 添加 CustomerAppService 单元测试 ([5708ec4](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/5708ec4303a192238a620c5ebdb7ef3fb2a23127))
* **integration:** 添加 Controller 单元测试和 Testcontainers 集成测试配置 ([5cc0dd2](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/5cc0dd276467db2cb0e8b4a73e82b2550eb9ad9c))


### 🔨 Build System

* **deps:** 移除未使用的 hutool 依赖与父 POM 重复依赖管理 ([a93f478](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/a93f47832b7017d40cb0b33015dda66fc7a7f0af))
* **enforcer:** 封堵 COLA、Hutool 与 Fastjson 依赖回流 ([e524231](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/e52423156452f7936861c98a7eb6e9879fafa7ac))
* **mimir:** 升级框架并启用严格质量门禁 ([ae05d94](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/ae05d9497f26efc24878a86a3c3000bfce54f1ad))
* **pom:** 清理根 POM 重复属性、默认仓库与 start 冗余依赖 ([d3935b9](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/d3935b91fa7243fb2166b56e43ee0674bec9daf8))
* **quality:** 启用 MapStruct 严格映射、依赖禁令与编译期依赖分析 ([75d36f5](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/75d36f532c1330e140e8c6983d582ffd357c2195))
* 升级后端构建与可执行镜像 ([83423ca](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/83423ca83c4f12e717ee6b1ac1227d822672c428))


### 👷 Continuous Integration

* **backend:** 固定 CI setup-java SHA 并同步 1.3.0 发布记录 ([38d7ab4](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/38d7ab4607c95d207c119474d408be7ebb3828a1))
* **backend:** 添加 test job，运行 ./mvnw verify ([e806be9](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/e806be98eaba2c8d9f081e62546203ac798aaed4))
* **deps:** bump actions/checkout from 6.0.2 to 7.0.0 ([f0ee373](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/f0ee3739af4d605d70fcaa206ee928060d33c336))
* **deps:** bump actions/checkout from 6.0.2 to 7.0.0 ([3d18760](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/3d18760028f08bac9e78ee05e6a9b2b3ecafa169))
* **deps:** bump actions/checkout from 6.0.2 to 7.0.0 ([b330d4a](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/b330d4a6f9073fe1f1f3fd952336e6151b19b9be))
* **deps:** bump actions/checkout from 6.0.2 to 7.0.0 ([14cd138](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/14cd1380d194cdd03fdc0a4615d833119a5fb1ea))
* **deps:** bump actions/checkout from 7.0.0 to 7.0.1 ([18a95e3](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/18a95e38bd288bfe8d740288c93e85c30168ce66))
* **deps:** bump actions/checkout from 7.0.0 to 7.0.1 ([c68cde0](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/c68cde0c7dbcc7f5317b60f5a9980a6a4a4e3dd3))
* **deps:** bump actions/github-script from 8.0.0 to 9.0.0 ([d9ef58d](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/d9ef58da035826acbdaf4f4043819a719bcac91f))
* **deps:** bump actions/setup-java from 5 to 6 ([#83](https://github.com/Yggdrasil-Labs/midgard-backend-template/issues/83)) ([036e956](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/036e9563d6fdac7d6973a2955b1b2099d2dfbb25))
* **deps:** bump actions/setup-java from 6.1.0 to 6.3.0 ([#105](https://github.com/Yggdrasil-Labs/midgard-backend-template/issues/105)) ([5b61b61](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/5b61b6165814e0780c8e594da0ad8544ad7e14d1))
* **deps:** bump googleapis/release-please-action from 4.4.0 to 4.4.1 ([7c6223d](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/7c6223dc0a01afbddde2752e9174ba83811df41c))
* **deps:** bump googleapis/release-please-action from 4.4.1 to 5.0.0 ([0fccb13](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/0fccb130d89437a41956245855d89365de6cbd19))
* **deps:** bump googleapis/release-please-action from 4.4.1 to 5.0.0 ([ca16ad9](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/ca16ad92229e26126d2dd037eaa48b8a5f4c7340))
* **deps:** bump softprops/action-gh-release from 1 to 3 ([d195122](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/d195122d414378513887d6123e4cc7e55afc3342))
* **deps:** bump softprops/action-gh-release from 3.0.0 to 3.0.1 ([bd81389](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/bd813896cc7ce47eae6b2db066063aa09fe64362))
* **deps:** bump softprops/action-gh-release from 3.0.0 to 3.0.1 ([9941919](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/9941919ae07c1723c9e33df6dbb6110f8a809a99))
* **deps:** bump softprops/action-gh-release from 3.0.1 to 3.0.2 ([8a00c8d](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/8a00c8d1c63a2bda56a857078b8c4410bc115494))
* **deps:** bump softprops/action-gh-release from 3.0.1 to 3.0.2 ([31092c2](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/31092c2d661f557e04c8b25b84b161b1186801ce))
* **deps:** bump softprops/action-gh-release from 3.0.3 to 3.0.5 ([#110](https://github.com/Yggdrasil-Labs/midgard-backend-template/issues/110)) ([77ab978](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/77ab978e143f68849c888072455564a5f9858884))
* **deps:** dependabot 忽略 springdoc 3.x 主版本更新 ([076d83d](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/076d83d13812ef9aef225e286c173e47362b41a9))
* **deps:** 升级 action-gh-release 至 3.0.3 ([#86](https://github.com/Yggdrasil-Labs/midgard-backend-template/issues/86)) ([e9720c7](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/e9720c763e11b8fa7bd7ee2a6dfa689eb73b5846))
* **deps:** 同步采纳 GitHub Actions 补丁版本升级 ([d981f40](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/d981f407f0a894ab6f9b39c3a7d492b4aaea3379))
* **deps:** 清理 Dependabot 中已移除或未使用的依赖规则 ([5589700](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/5589700b96aaf515d5dd6f7fc2698141b5a5b173))
* **docs:** 检查文档链接、索引和结构参考 ([bff3ec3](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/bff3ec3d558eb746d9ea46363cb36f9537dba16a))
* **hygiene:** 接入外部 Action SHA 与 Dependabot 卫生门禁 ([643cbf5](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/643cbf59be560ad52bf9f3f03c748473da43db80))
* **release:** 加固后端镜像构建与版本恢复 ([8f4a044](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/8f4a0442e6df3d8f7c944c64ac9576e8c838a741))
* **release:** 隔离后端发布构建并完善架构与文档检查 ([#109](https://github.com/Yggdrasil-Labs/midgard-backend-template/issues/109)) ([05c7f69](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/05c7f6903ef51551124a8aa8614c87d09bcf98bf))
* **release:** 隔离后端构建并复用已验证的可执行包 ([3f920ee](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/3f920ee7b24465c8264b29ad5374fb08b5cddfa3))
* 统一所有PR的质量检查入口 ([a0aa017](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/a0aa0172c9099baf0873e75da11028ad09a0ff0b))


### 🔧 Miscellaneous Chores

* **backend:** 迭代3工程规范改善（ArchUnit/CORS/logback/Dockerfile） ([0575dd2](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/0575dd2969c911b67ef559e67aa18c16049eb0a9))
* **build:** 移除脚本模式下无用的 maven-wrapper.jar ([1d0dfce](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/1d0dfcea0b4c1b17b496c656cd6fdfa4421696da))
* bump version to 1.2.1-SNAPSHOT for next development cycle ([cbe68a5](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/cbe68a53f7cabe6cabcd691ccd95db1d6c5de7b5))
* **db:** 清理重复迁移目录并统一维护入口 ([fe5689b](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/fe5689baa385d32ae066dcedc42dac6608e8ebd0))
* **deps-dev:** bump com.diffplug.spotless:spotless-maven-plugin ([d16c29f](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/d16c29f776aa6602a1b5c23a47701a701155a068))
* **deps-dev:** bump com.diffplug.spotless:spotless-maven-plugin ([eb61f6c](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/eb61f6ce3eefcc7f64631c6305cab08900aaaeb7))
* **deps-dev:** bump com.diffplug.spotless:spotless-maven-plugin ([#82](https://github.com/Yggdrasil-Labs/midgard-backend-template/issues/82)) ([9ed5970](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/9ed597007bebeb2d5dd53140c8f8f74a9c5aaaf3))
* **deps-dev:** bump com.diffplug.spotless:spotless-maven-plugin from 3.4.0 to 3.8.0 ([669ee96](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/669ee9654d18b8109904eeed890c90f85310b9dc))
* **deps-dev:** bump com.tngtech.archunit:archunit-junit5 ([fd212e5](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/fd212e5f433f6710d768b81671ac1175916ee3f5))
* **deps-dev:** bump com.tngtech.archunit:archunit-junit5 ([0e181ef](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/0e181ef17519ea361bf30ff219839aaa6a9f52b3))
* **deps-dev:** bump com.tngtech.archunit:archunit-junit5 from 1.3.0 to 1.4.2 ([7883437](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/7883437c6cc5697cd68af936e68b2e782a3672ef))
* **deps-dev:** bump com.tngtech.archunit:archunit-junit5 from 1.4.2 to 1.5.0 ([64b4e69](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/64b4e69d78d3025efda0230af4ac311f1ae2a374))
* **deps-dev:** bump org.testcontainers:junit-jupiter ([96bd6ab](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/96bd6abfc15e4bbbdd6fdc6061fdc3ff17ff17c2))
* **deps-dev:** bump org.testcontainers:junit-jupiter from 1.20.4 to 1.21.4 ([fda4008](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/fda4008ce4359f701479d9610801b02ed12157f3))
* **deps-dev:** bump org.testcontainers:mysql from 1.20.4 to 1.21.4 ([6d85c72](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/6d85c72dc68e8f85be91ea3d0bb9264bb1ab05ae))
* **deps-dev:** bump org.testcontainers:mysql from 1.20.4 to 1.21.4 ([31b227a](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/31b227a89740a5f1bbacb503bead9378e41c57ae))
* **deps-dev:** 升级 Spotless Maven 插件至 3.9.0 ([#77](https://github.com/Yggdrasil-Labs/midgard-backend-template/issues/77)) ([487601f](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/487601f574aaef3d69e5461d88d3ac2688a77ca4))
* **deps:** bump io.github.yggdrasil-labs:mimir-boot-bom ([6258261](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/62582616583561190d0a4c877406e0c26041860b))
* **deps:** bump io.github.yggdrasil-labs:mimir-boot-bom from 2.0.4 to 2.1.0 ([ce60728](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/ce607288c1116123bc4233a642f87a8193835cdf))
* **deps:** bump io.github.yggdrasil-labs:mimir-boot-parent ([c876ff1](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/c876ff1961d468df6f7d771ee9f39360f1af010a))
* **deps:** bump io.github.yggdrasil-labs:mimir-boot-parent from 2.0.4 to 2.1.0 ([20ab360](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/20ab360ea99453719208c0a69816c82388ab3091))
* **deps:** bump org.apache.maven:apache-maven from 3.9.16 to 3.10.3 ([#107](https://github.com/Yggdrasil-Labs/midgard-backend-template/issues/107)) ([80c01d3](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/80c01d3b84141643834b2283f56126d13ef26769))
* **deps:** bump org.apache.maven:apache-maven from 3.9.9 to 3.9.16 ([299efd3](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/299efd336be87f872ad26aba05dae028d0381057))
* **deps:** bump org.apache.maven:apache-maven from 3.9.9 to 3.9.16 ([fedfa3d](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/fedfa3dca4b5723f7480e381e81790ad20911c38))
* **deps:** bump org.apache.maven.wrapper:maven-wrapper ([36e8d5d](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/36e8d5d03642a74b351e87eea892663b35f266c2))
* **deps:** bump org.apache.maven.wrapper:maven-wrapper from 3.3.2 to 3.3.4 ([c110c32](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/c110c32aa86ab680628d2e1fdfd75653b9895e06))
* **deps:** 升级 Failsafe 至 3.6.1 ([#99](https://github.com/Yggdrasil-Labs/midgard-backend-template/issues/99)) ([eaf769c](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/eaf769c9e98cda97c2b94c7fe64100ef3f2f0694))
* **deps:** 升级 mimir-boot 至 2.2.0 ([ebe8347](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/ebe83479aeaab6e7ec22e2362b9247c71d065d7d))
* **deps:** 升级后端构建测试依赖与工作流组件 ([c7043d2](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/c7043d27c6adf490e98ee1f267b9406922b93446))
* 忽略 start/logs 目录 ([abc4169](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/abc41698a53201aa4fc7fe5adb75afaa0725b45a))


### 💄 Code Style

* **adapter:** 将 CustomerController 通配符导入改为显式导入 ([88eacfb](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/88eacfb9bf722db4e15162b8e03fef5437d01411))

## [1.2.0](https://github.com/Yggdrasil-Labs/midgard-backend-template/compare/v1.1.0...v1.2.0) (2026-03-28)


### ✨ Features

* ✨ Feature: 支持容器化构建 ([c64e2a9](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/c64e2a96b50409ecbd75d84d59ed600a94b85f41)), closes [#33](https://github.com/Yggdrasil-Labs/midgard-backend-template/issues/33)


### 🐛 Bug Fixes

* 🐛 Bug: spotless apply应该在maven的process-sources阶段 ([3587828](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/3587828834feb18e1cb82c9066b7e4a0f327ecaf)), closes [#34](https://github.com/Yggdrasil-Labs/midgard-backend-template/issues/34)
* 更新文件权限并改进 Dockerfile 以进行非 root 用户设置 ([a7a926f](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/a7a926fc7dc89a36348841afff0d30291c13d27e))


### 📝 Documentation

* 完善Agents规范 ([5b3c748](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/5b3c748b2ee8de18c5ad8ecc5ba9b673ffcedad5))
* 将 OpenSpec 指令添加到 AGENTS.md，以获取 AI 助手关于提案和更改的指南 ([2769a8a](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/2769a8a0e432a7d49751f2a0f3846709afaa02ba))
* 新增 AI Agent 指令文档 (AGENTS.md)，定义 AI 行为规范和工作流程 ([04580fd](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/04580fd7b7a35dc35267d1f9f7aead71639527e9))
* 更新 README，调整各层职责和命名规范，明确 Client 层与 App 层的关系 ([b653e86](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/b653e86ab76b74238d3261e373a941408d64a589))
* 更新 依赖关系 ([02a5bdd](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/02a5bdd334cfac0510f0b0af017a3c708bbc9596))
* 更新工作流文档，调整触发条件和步骤说明，增加 Docker 镜像发布支持 ([3fa59fb](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/3fa59fb0d8484fe73e1af1fee7de8fe0ad16823b))


### ♻️ Code Refactoring

* 删除不再使用的客户适配器和相关类，更新包结构说明 ([ddc207a](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/ddc207a6078afb6b6f59434a221e27193efe5e5c))
* 调整包结构为io.yggdrasil.labs.midgard ([37218f4](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/37218f496784bac89ffb0c1c3aec35d9c5448279))
* 适配层重构，依赖关系调整为直接依赖应用层，更新相关DTO和命令类以支持新的架构 ([35a6eaf](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/35a6eafdc76423a7167ed200ee574455929c2731))


### 👷 Continuous Integration

* **deps:** bump actions/checkout from 6.0.1 to 6.0.2 ([5fca516](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/5fca516473d7b0bffbca695f6ad147e44ca2db2e))
* **deps:** bump docker/build-push-action from 5 to 6 ([0dcfee4](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/0dcfee41535f2394ae27d90ac4480314de265951))
* **deps:** bump docker/build-push-action from 6 to 7 ([9f1db25](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/9f1db25db9d21475f5587f3f2e7ea47bab3be87d))
* **deps:** bump docker/login-action from 3 to 4 ([b387f0d](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/b387f0d912fff7dd4acf595fcfecf2e180917fbb))
* **deps:** bump docker/metadata-action from 5 to 6 ([b01fa34](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/b01fa342ff45380ad7ed0efc309ac5c548cbb55c))
* **deps:** bump docker/setup-buildx-action from 3 to 4 ([74d9be1](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/74d9be142494180c884fe2c664fc654f00bf2968))
* **deps:** bump docker/setup-qemu-action from 3 to 4 ([7889c81](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/7889c81218352a52dfd88b7ccfb985e5d087ef08))
* **deps:** bump googleapis/release-please-action from 4.2.0 to 4.4.0 ([7ec68a7](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/7ec68a78fc81c3d33eef35e97b7b0c6bb976534a))
* normalize Docker image name in release workflow ([4b9f42d](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/4b9f42db4c9fd92e851ada87e36b7e2c48a8bc21))
* **release:** 支持将镜像发布到gpr ([17911b4](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/17911b4bb445df63059e58ab718ce3b6dc0559ec))
* 修改判断逻辑，避免误升级 ([fb1e202](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/fb1e2029d3c5463f822dbdfa07c2efcc1424886d))


### 🔧 Miscellaneous Chores

* active profile local ([ae81e49](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/ae81e49ded3f89a4a68599b091fe7aa3731bcc89))
* bump version to 1.1.1-SNAPSHOT for next development cycle ([58117f6](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/58117f60f2087738bc67291de202e7dba5a5fe30))
* **deps-dev:** bump com.diffplug.spotless:spotless-maven-plugin ([7c79d1a](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/7c79d1a27256716f4eda07ee4731e79fd6594ef2))
* **deps-dev:** bump com.diffplug.spotless:spotless-maven-plugin ([a57e5a7](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/a57e5a7d90b186854e98162656409cd5463f144a))
* **deps-dev:** bump com.diffplug.spotless:spotless-maven-plugin ([404698f](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/404698f25234ac4c01457086d62a4c99620d3a29))
* **deps:** bump io.github.yggdrasil-labs:mimir-boot-bom ([29b6fc8](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/29b6fc88474ff168c1cdf3fee0c891678930b582))
* **deps:** bump io.github.yggdrasil-labs:mimir-boot-parent ([8e182aa](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/8e182aa5c4e9b2a07bb15f7daffeef544ca71cd4))
* **deps:** 调整项目的依赖关系 ([bed5557](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/bed55571488fed8395a0f5baa0e4450202b9a955))
* 升级parent到2.0.0，修改groupId ([abe6b2a](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/abe6b2ab90a15d4a38c6ef24d17134eb8f56a283))
* 更新依赖项的groupId为io.github.yggdrasil-labs，以统一命名规范 ([a5b845b](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/a5b845b0f037e6466c92b51f8d230f275aa00327))

## [1.1.0](https://github.com/Yggdrasil-Labs/midgard-backend-template/compare/v1.0.0...v1.1.0) (2025-12-10)


### ✨ Features

* 增加db目录 ([04060da](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/04060dac1d8f85a8068f5a3ac6a7a827c33b5eff))


### 🐛 Bug Fixes

* 🐛 Bug: Code界面的README展示错误 ([4594210](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/459421058d20e077cd93f5b5e04477366325bc73)), closes [#18](https://github.com/Yggdrasil-Labs/midgard-backend-template/issues/18)
* 删除数据库信息 ([c38b2fb](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/c38b2fb4484f74d35fe2cdf0fec8948a2e1423ab))
* 避免infra层与app层的转换器命名重复 ([e5c452f](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/e5c452f799496a3ac7dc3728f601445f37d1a293))


### 📝 Documentation

* 新增工作流的相关文档 ([36765b3](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/36765b3d3f0f5d71a6f42f4bc6d194545754761d))
* 更新文档 ([9144473](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/91444735af2d3a7b98e575a21abd0eea0f0524e2))
* 更新文档引用 ([d79cfae](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/d79cfae05118634bbddd71a31916ed71c0803213))


### ✅ Tests

* 移除start层的test代码 ([b2027e1](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/b2027e13f544514d80d39d7b3a22d23b366be029))


### 👷 Continuous Integration

* action的依赖升级 ([83f6fef](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/83f6fef46673d304a15bff637d94ef81e80f721f))
* **cerate-tag:** 清除 checkout 步骤设置的 GITHUB_TOKEN 凭证 ([c392217](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/c3922178c9c1c5e91cc1a1b07f749e55a0839ff0))
* **create-tag:** 不持久化GITHUB_TOKEN ([f3f7f08](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/f3f7f08efc247be2f40a6203949a44f845d8d325))
* **create-tag:** 优化检查 release PR是否已合入的逻辑 ([9c1f654](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/9c1f654af496a0e47040907494964bd5bd48ee8e))
* **create-tag:** 增加手动执行能力，强制使用PAT ([17b53ab](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/17b53abd1920c875cbe7f353eebc81aa6c474db6))
* **release-please:** PR就使用默认的格式，也不需要bootstrap-sha记录上次发布点 ([6f535ca](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/6f535ca8c4e28b1f990a9026ed8d8e2403b9571d))
* **release-please:** 不在工作流中写死仓库名 ([a157927](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/a1579271198add469e8fa6613ad6e7b461b3840b))
* **release-please:** 修复没打自定义标签问题 ([2737674](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/273767480d04dbd3302d9f53441e7048029a424b))
* **release-please:** 去掉package-name，PR的title默认会使用当前仓库名 ([320a31d](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/320a31df13ffc9256f8c536244985b3f072be5e0))
* **release-please:** 指定PR的title模板 ([2f8a728](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/2f8a728a9c1b4af891d6b19d1b9b7dbcbd63f1d4))
* **release-please:** 正确获取pom的reversion ([350cf12](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/350cf12d3dc9555d2420dbec58f4ac7f52e8aa2c))
* **release-please:** 禁用自动创建Github Release/Tag ([f914e42](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/f914e424d562834080c155ecc3570f54b892fd01))
* **release-please:** 简化流水线，修复没打自定义标签问题 ([a69f1de](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/a69f1de7cebe3cd45d4fae4885c9d8d4a3a57899))
* **release-please:** 自动重试打标签 ([b4e2df3](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/b4e2df316135aa34f6475f707718cb5c7c5ea908))
* **release:** Release Note 增加Icon ([805c6d6](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/805c6d67aec754d1ce2115122c1d1e26a6e5c009))
* 工作流优化 ([560456d](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/560456d5f308e3a75d91ccb9d1a862d7655ebc4f))
* 简化release please，不需要额外更新revision ([eb56125](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/eb561258bd74eb984ca71d94d56f95ba31f92736))


### 🔧 Miscellaneous Chores

* 修正bootstrap-sha ([4baf74d](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/4baf74dc303125c4f068b0a3a8b11d02502a7728))
* 忽略 application-local.yml ([71e1021](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/71e10211f260026ef7f9f95b1a2de5e62449d80d))
* 校验API依赖升级 ([3702b6a](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/3702b6a994df496435f8284ce6632cfa2c972f28))
* 统一author ([62bb6eb](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/62bb6ebfff443deaa6eb3aa66fa9388bf95f17fc))

## 1.0.0 (2025-12-06)


### Bug Fixes

* add missing import for Application class in TestApplication ([d23e2c2](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/d23e2c2f242285d81cd63aaffc601faf534b9165))
* 修复编译错误 ([0c36ddb](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/0c36ddb381c778a4657df97645dab964fe1c85fe))


### Code Refactoring

* 代码优化 ([45d1e34](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/45d1e3422f51b13b239d67321feb9e8f3ad915d1))
* 优化类命名与分包策略 ([26546ea](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/26546ea61590598180c354b289e79d08532da389))
* 优化类命名与分包策略 ([df08de1](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/df08de1880b85cf766a3147913ff2f420f75aa8f))
* 优化类命名与分包策略，完善package-info与README ([487aea2](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/487aea2a82d0b376d9ac9d51c8781a511d5358d0))


### Tests

* 修复编译错误 ([64695ce](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/64695cedba95cf1804953102eb3915dcc6f6c3eb))


### Build System

* 为 Maven Wrapper 添加可执行权限 ([f0585a6](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/f0585a600209d97bb527b154083507f54e5aed44))
* 编译时自动格式化 ([ec13c1c](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/ec13c1c9ecd8bebd20f704fc77c08eb93df82627))


### Continuous Integration

* **ci:** 修复ci报错 ([05a1eb5](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/05a1eb57d361071e7ef76a4255a23fa0527a18e5))
* **ci:** 修复ci报错 ([72c3807](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/72c3807281bd15144ba66c1ecd6bb2ea205286f7))
* **ci:** 修复ci报错 ([a76e9ad](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/a76e9ad45a733cc34868c0350f2d6564d22dc2ed))
* **workflow:** Add GitHub Actions workflow for syncing labels ([0f52a74](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/0f52a7426ba68a7909a4371e34c24285ea5199ac))
* 新增常用工作流 ([0b91abb](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/0b91abb2e6c8611b0e4b387fa158d1aa33822784))
* 流水线调整 ([ddc26a6](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/ddc26a68854b9747185b64b3924e51ca37e9bbff))
* 跳过单元测试 ([76752bf](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/76752bf7385d09896ed75fd34725ec413b5f8a56))


### Miscellaneous Chores

* 更新README、支持mvnw ([b3deda0](https://github.com/Yggdrasil-Labs/midgard-backend-template/commit/b3deda074628904686bfd764313ea6fe9e9ebe13))
