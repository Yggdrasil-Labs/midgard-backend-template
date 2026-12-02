package io.yggdrasil.labs.midgard.infrastructure.archfixture;

/** 架构规则的隔离infrastructure层夹具，仅供显式类列表导入。 */
public interface InfrastructureFixtures {
    /** 基础设施层标记。 */
    interface Plain {}

    /** 合法的领域接口依赖。 */
    interface Legal {
        /** 返回领域模型。 */
        io.yggdrasil.labs.midgard.domain.archfixture.DomainFixtures.Plain domain();
    }
}
