package io.yggdrasil.labs.midgard.start;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.classes;
import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.methods;
import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;
import static com.tngtech.archunit.library.Architectures.layeredArchitecture;

import com.tngtech.archunit.core.importer.ImportOption;
import com.tngtech.archunit.junit.AnalyzeClasses;
import com.tngtech.archunit.junit.ArchTest;
import com.tngtech.archunit.lang.ArchRule;
import com.yggdrasil.labs.common.response.R;
import com.yggdrasil.labs.test.arch.ColaArchRules;

@AnalyzeClasses(
        packages = "io.yggdrasil.labs.midgard",
        importOptions = ImportOption.DoNotIncludeTests.class)
class ArchitectureTest {

    @ArchTest
    static final ArchRule recommendedRules = ColaArchRules.recommended("io.yggdrasil.labs.midgard");

    // 推荐预设不包含 Start，保留项目原有的启动层与全依赖保护。
    @ArchTest
    static final ArchRule layerDependencies =
            layeredArchitecture()
                    .consideringAllDependencies()
                    .layer("Start")
                    .definedBy("..start..")
                    .layer("Adapter")
                    .definedBy("..adapter..")
                    .layer("App")
                    .definedBy("..app..")
                    .layer("Domain")
                    .definedBy("..domain..")
                    .layer("Infrastructure")
                    .definedBy("..infrastructure..")
                    .whereLayer("Adapter")
                    .mayOnlyBeAccessedByLayers("Start")
                    .whereLayer("App")
                    .mayOnlyBeAccessedByLayers("Adapter", "Start")
                    .whereLayer("Domain")
                    .mayOnlyBeAccessedByLayers("App", "Infrastructure", "Start")
                    .whereLayer("Infrastructure")
                    .mayOnlyBeAccessedByLayers("Start")
                    .whereLayer("Start")
                    .mayNotBeAccessedByAnyLayer();

    @ArchTest
    static final ArchRule infraConvertorsShouldEndWithInfraConvertor =
            classes()
                    .that()
                    .resideInAPackage("..infrastructure..convertor..")
                    .and()
                    .areAnnotatedWith("org.mapstruct.Mapper")
                    .should()
                    .haveSimpleNameEndingWith("InfraConvertor")
                    .because(
                            "Infrastructure 层 MapStruct 转换器必须以 InfraConvertor 结尾"
                                    + "（如 CustomerInfraConvertor），避免与 App 层 Convertor 重名"
                                    + "（见 ARCHITECTURE.md 命名约束）");

    @ArchTest
    static final ArchRule noLocalControllerAdvice =
            noClasses()
                    .should()
                    .beAnnotatedWith("org.springframework.web.bind.annotation.RestControllerAdvice")
                    .orShould()
                    .beAnnotatedWith("org.springframework.web.bind.annotation.ControllerAdvice")
                    .because(
                            "异常处理统一复用 Mimir MimirExceptionHandler，"
                                    + "禁止新增本地 @RestControllerAdvice/@ControllerAdvice"
                                    + "（见 docs/design-docs/arch-api-contract.md）");

    @ArchTest
    static final ArchRule restControllersShouldReturnMimirR =
            methods()
                    .that()
                    .areDeclaredInClassesThat()
                    .areAnnotatedWith("org.springframework.web.bind.annotation.RestController")
                    .and()
                    .areMetaAnnotatedWith("org.springframework.web.bind.annotation.RequestMapping")
                    .should()
                    .haveRawReturnType(R.class)
                    .because(
                            "REST Controller 映射端点必须统一返回 Mimir R<T> 信封（见"
                                    + " docs/design-docs/arch-api-contract.md），禁止返回裸实体或旧 COLA"
                                    + " Response");
}
