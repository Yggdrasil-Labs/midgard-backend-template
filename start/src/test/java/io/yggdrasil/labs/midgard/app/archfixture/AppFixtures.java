package io.yggdrasil.labs.midgard.app.archfixture;

/** 架构规则的隔离app层夹具，仅供显式类列表导入。 */
public interface AppFixtures {
    /** 应用层标记。 */
    interface Plain {}

    /** 合法的应用编排依赖。 */
    interface Legal {
        /** 返回领域模型。 */
        io.yggdrasil.labs.midgard.domain.archfixture.DomainFixtures.Plain domain();

        /** 返回外部契约。 */
        io.yggdrasil.labs.midgard.client.archfixture.ClientFixtures.Plain client();
    }

    /** 与领域层形成循环。 */
    interface Cycle {
        /** 返回循环另一端。 */
        io.yggdrasil.labs.midgard.domain.archfixture.DomainFixtures.Cycle domain();
    }
}
