package io.yggdrasil.labs.midgard.client.archfixture;

/** 架构规则的隔离client层夹具，仅供显式类列表导入。 */
public interface ClientFixtures {
    /** 独立契约。 */
    interface Plain {}

    /** 违规的契约层反向依赖。 */
    interface UsesApp {
        /** 返回应用类型以形成真实依赖。 */
        io.yggdrasil.labs.midgard.app.archfixture.AppFixtures.Plain app();
    }
}
