package io.yggdrasil.labs.midgard.start.archfixture;

import org.springframework.boot.test.context.SpringBootTest;

/** 仅用于验证测试规范 ArchUnit 规则的负例夹具，不会被生产扫描或常规测试执行。 */
public final class StartTestConventionFixtures {

    private StartTestConventionFixtures() {}

    @SpringBootTest
    public static class SpringBootTestFixture {}
}
