package io.yggdrasil.labs.midgard.adapter.archfixture;

/** 架构规则的隔离adapter层夹具，仅供显式类列表导入。 */
public interface AdapterFixtures {
    /** 适配层标记。 */
    interface Plain {}

    /** 合法的协议适配依赖。 */
    interface Legal {
        /** 返回应用服务。 */
        io.yggdrasil.labs.midgard.app.archfixture.AppFixtures.Legal app();

        /** 返回外部契约。 */
        io.yggdrasil.labs.midgard.client.archfixture.ClientFixtures.Plain client();
    }
}
