package io.yggdrasil.labs.midgard.start.archfixture;

/** 架构规则的隔离start层夹具，仅供显式类列表导入。 */
public interface StartFixtures {
    /** 启动层标记。 */
    interface Plain {}

    /** 合法的启动装配依赖。 */
    interface Legal {
        /** 返回协议适配类型。 */
        io.yggdrasil.labs.midgard.adapter.archfixture.AdapterFixtures.Legal adapter();

        /** 返回基础设施类型。 */
        io.yggdrasil.labs.midgard.infrastructure.archfixture.InfrastructureFixtures.Legal
                infrastructure();
    }
}
