package io.yggdrasil.labs.midgard.start;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.stream.Stream;

import org.junit.jupiter.api.Test;

import com.tngtech.archunit.core.domain.JavaClasses;
import com.tngtech.archunit.core.importer.ClassFileImporter;
import com.tngtech.archunit.core.importer.ImportOption;
import com.tngtech.archunit.junit.AnalyzeClasses;
import com.tngtech.archunit.lang.ArchRule;

import io.yggdrasil.labs.midgard.adapter.archfixture.AdapterFixtures;
import io.yggdrasil.labs.midgard.adapter.archfixture.web.BadControllerFixtures;
import io.yggdrasil.labs.midgard.app.archfixture.AppFixtures;
import io.yggdrasil.labs.midgard.client.archfixture.ClientFixtures;
import io.yggdrasil.labs.midgard.domain.archfixture.DomainFixtures;
import io.yggdrasil.labs.midgard.infrastructure.archfixture.InfrastructureFixtures;
import io.yggdrasil.labs.midgard.infrastructure.archfixture.convertor.BadCustomerConvertor;
import io.yggdrasil.labs.midgard.start.archfixture.StartFixtures;

class ArchitectureRulesTest {

    @Test
    void acceptsLegalBusinessDependencies() {
        JavaClasses classes = legalFixtures();
        ArchitectureTest.recommendedRules.check(classes);
        ArchitectureTest.layerDependencies.check(classes);
    }

    @Test
    void acceptsStartAssembly() {
        JavaClasses classes =
                fixtures(
                        StartFixtures.Legal.class,
                        AdapterFixtures.Legal.class,
                        AppFixtures.Legal.class,
                        InfrastructureFixtures.Legal.class);
        ArchitectureTest.recommendedRules.check(classes);
        ArchitectureTest.layerDependencies.check(classes);
    }

    @Test
    void rejectsDomainToClient() {
        assertRejected(
                ArchitectureTest.recommendedRules,
                fixtures(DomainFixtures.UsesClient.class),
                DomainFixtures.UsesClient.class,
                ClientFixtures.Plain.class);
    }

    @Test
    void rejectsDomainPersistenceAnnotation() {
        assertRejected(
                ArchitectureTest.recommendedRules,
                fixtures(DomainFixtures.Persistent.class),
                DomainFixtures.Persistent.class,
                com.baomidou.mybatisplus.annotation.TableName.class);
    }

    @Test
    void rejectsClientToApp() {
        assertRejected(
                ArchitectureTest.recommendedRules,
                fixtures(ClientFixtures.UsesApp.class),
                ClientFixtures.UsesApp.class,
                AppFixtures.Plain.class);
    }

    @Test
    void rejectsDomainSpringDependency() {
        assertRejected(
                ArchitectureTest.recommendedRules,
                fixtures(DomainFixtures.UsesSpring.class),
                DomainFixtures.UsesSpring.class,
                org.springframework.context.ApplicationContext.class);
    }

    @Test
    void rejectsBusinessDependencyOnStart() {
        assertRejected(
                ArchitectureTest.layerDependencies,
                fixtures(DomainFixtures.UsesStart.class),
                DomainFixtures.UsesStart.class,
                StartFixtures.Plain.class);
    }

    @Test
    void reportsPackageCycleInRecommendedCombination() {
        JavaClasses classes = fixtures(AppFixtures.Cycle.class, DomainFixtures.Cycle.class);
        assertRejected(
                ArchitectureTest.recommendedRules,
                classes,
                AppFixtures.Cycle.class,
                DomainFixtures.Cycle.class);
        assertThat(
                        ArchitectureTest.recommendedRules
                                .evaluate(classes)
                                .getFailureReport()
                                .toString())
                .contains("Cycle detected");
    }

    @Test
    void productionImportIncludesBusinessLayersAndExcludesTests() {
        AnalyzeClasses configuration = ArchitectureTest.class.getAnnotation(AnalyzeClasses.class);
        assertThat(configuration.packages()).containsExactly("io.yggdrasil.labs.midgard");
        assertThat(configuration.importOptions())
                .containsExactly(ImportOption.DoNotIncludeTests.class);
        JavaClasses classes =
                new ClassFileImporter()
                        .withImportOption(new ImportOption.DoNotIncludeTests())
                        .importPackages(configuration.packages());
        assertThat(classes).isNotEmpty();
        for (String layer : new String[] {"adapter", "app", "domain", "infrastructure"}) {
            assertThat(classes)
                    .anyMatch(
                            type ->
                                    type.getPackageName()
                                            .startsWith(
                                                    "io.yggdrasil.labs.midgard." + layer + "."));
        }
        assertThat(classes)
                .noneMatch(
                        type ->
                                type.getPackageName().contains(".archfixture")
                                        || type.getName()
                                                .equals(ArchitectureRulesTest.class.getName())
                                        || type.getSource()
                                                .orElseThrow()
                                                .getUri()
                                                .toString()
                                                .contains("/test-classes/"));
        ArchitectureTest.recommendedRules.check(classes);
        ArchitectureTest.layerDependencies.check(classes);
        ArchitectureTest.infraConvertorsShouldEndWithInfraConvertor.check(classes);
        ArchitectureTest.noLocalControllerAdvice.check(classes);
        ArchitectureTest.restControllersShouldReturnMimirR.check(classes);
    }

    @Test
    void rejectsInfraConvertorWithoutSuffix() {
        JavaClasses classes = new ClassFileImporter().importClasses(BadCustomerConvertor.class);
        var result = ArchitectureTest.infraConvertorsShouldEndWithInfraConvertor.evaluate(classes);
        assertThat(result.hasViolation()).isTrue();
        assertThat(result.getFailureReport().toString())
                .contains(BadCustomerConvertor.class.getName(), "InfraConvertor");
    }

    @Test
    void rejectsLocalControllerAdvice() {
        JavaClasses classes =
                new ClassFileImporter().importClasses(BadControllerFixtures.LocalAdvice.class);
        var result = ArchitectureTest.noLocalControllerAdvice.evaluate(classes);
        assertThat(result.hasViolation()).isTrue();
        assertThat(result.getFailureReport().toString())
                .contains(
                        BadControllerFixtures.LocalAdvice.class.getName(), "MimirExceptionHandler");
    }

    @Test
    void rejectsRestControllerReturningNonMimirR() {
        JavaClasses classes =
                new ClassFileImporter()
                        .importClasses(BadControllerFixtures.NonEnvelopeController.class);
        var result = ArchitectureTest.restControllersShouldReturnMimirR.evaluate(classes);
        assertThat(result.hasViolation()).isTrue();
        assertThat(result.getFailureReport().toString())
                .contains(
                        BadControllerFixtures.NonEnvelopeController.class.getName(),
                        "rawString",
                        "Mimir R<T>");
    }

    private static JavaClasses legalFixtures() {
        return fixtures(
                AdapterFixtures.Legal.class,
                AppFixtures.Legal.class,
                InfrastructureFixtures.Legal.class);
    }

    private static JavaClasses fixtures(Class<?>... scenario) {
        Class<?>[] markers = {
            StartFixtures.Plain.class,
            AdapterFixtures.Plain.class,
            AppFixtures.Plain.class,
            DomainFixtures.Plain.class,
            InfrastructureFixtures.Plain.class,
            ClientFixtures.Plain.class
        };
        return new ClassFileImporter()
                .importClasses(
                        Stream.concat(Stream.of(markers), Stream.of(scenario))
                                .distinct()
                                .toArray(Class<?>[]::new));
    }

    private static void assertRejected(
            ArchRule rule, JavaClasses classes, Class<?> source, Class<?> target) {
        var result = rule.evaluate(classes);
        assertThat(result.hasViolation()).isTrue();
        assertThat(result.getFailureReport().toString())
                .contains(source.getName(), target.getName());
    }
}
