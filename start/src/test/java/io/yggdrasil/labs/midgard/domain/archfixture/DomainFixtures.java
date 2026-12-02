package io.yggdrasil.labs.midgard.domain.archfixture;

/** 架构规则的隔离domain层夹具，仅供显式类列表导入。 */
public interface DomainFixtures {
    /** 纯领域类型。 */
    interface Plain {}

    /** 违规的领域到契约依赖。 */
    interface UsesClient {
        /** 返回外部契约类型。 */
        io.yggdrasil.labs.midgard.client.archfixture.ClientFixtures.Plain client();
    }

    /** 违规的领域持久化映射。 */
    @com.baomidou.mybatisplus.annotation.TableName("arch_fixture")
    interface Persistent {}

    /** 违规的领域框架依赖。 */
    interface UsesSpring {
        /** 返回真实框架类型。 */
        org.springframework.context.ApplicationContext context();
    }

    /** 与应用层形成循环。 */
    interface Cycle {
        /** 返回循环另一端。 */
        io.yggdrasil.labs.midgard.app.archfixture.AppFixtures.Cycle app();
    }

    /** 违规的业务层到启动层依赖。 */
    interface UsesStart {
        /** 返回启动层类型。 */
        io.yggdrasil.labs.midgard.start.archfixture.StartFixtures.Plain start();
    }
}
