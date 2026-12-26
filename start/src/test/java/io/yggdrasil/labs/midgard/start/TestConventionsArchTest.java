package io.yggdrasil.labs.midgard.start;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;
import static org.assertj.core.api.Assertions.assertThat;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

import org.junit.jupiter.api.Test;

import com.tngtech.archunit.core.domain.JavaClasses;
import com.tngtech.archunit.core.importer.ClassFileImporter;
import com.tngtech.archunit.lang.ArchRule;

import io.yggdrasil.labs.midgard.start.archfixture.StartTestConventionFixtures;

/** 防止测试代码中混入启动 Spring 上下文的集成测试注解。 */
class TestConventionsArchTest {

    private static final List<String> MODULES =
            List.of("client", "domain", "app", "adapter", "infrastructure", "start");

    static final ArchRule NO_SPRING_CONTEXT_TESTS =
            noClasses()
                    .should()
                    .beAnnotatedWith("org.springframework.boot.test.context.SpringBootTest")
                    .orShould()
                    .beAnnotatedWith(
                            "org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest")
                    .orShould()
                    .beAnnotatedWith(
                            "org.springframework.boot.test.autoconfigure.orm.jpa.DataJpaTest")
                    .orShould()
                    .beAnnotatedWith("org.mybatis.spring.boot.test.autoconfigure.MybatisTest")
                    .because(
                            "本项目仅维护单元测试、MockMvc standalone 与 ArchUnit，禁止在测试中启动 Spring 上下文"
                                    + "（见 docs/engineering/development.md#测试范围）；"
                                    + "Controller 测试请改用 MockMvcBuilders.standaloneSetup(...)");

    @Test
    void testClassesDoNotUseSpringContextAnnotations() {
        Path cwd = Path.of("").toAbsolutePath().normalize();
        Path repoRoot = Files.isRegularFile(cwd.resolve("start/pom.xml")) ? cwd : cwd.getParent();
        List<Path> testClassDirs =
                MODULES.stream()
                        .map(
                                module ->
                                        repoRoot.resolve(module)
                                                .resolve("target/test-classes")
                                                .toAbsolutePath()
                                                .normalize())
                        .filter(Files::isDirectory)
                        .distinct()
                        .toList();
        assertThat(testClassDirs).isNotEmpty();

        JavaClasses classes =
                new ClassFileImporter()
                        .withImportOption(location -> !location.contains("/archfixture/"))
                        .importPaths(testClassDirs);
        assertThat(classes).isNotEmpty();
        NO_SPRING_CONTEXT_TESTS.check(classes);
    }

    @Test
    void rejectsSpringBootTestFixture() {
        JavaClasses classes =
                new ClassFileImporter()
                        .importClasses(StartTestConventionFixtures.SpringBootTestFixture.class);

        var result = NO_SPRING_CONTEXT_TESTS.evaluate(classes);
        assertThat(result.hasViolation()).isTrue();
        assertThat(result.getFailureReport().toString())
                .contains(
                        StartTestConventionFixtures.SpringBootTestFixture.class.getName(),
                        "MockMvcBuilders.standaloneSetup");
    }
}
