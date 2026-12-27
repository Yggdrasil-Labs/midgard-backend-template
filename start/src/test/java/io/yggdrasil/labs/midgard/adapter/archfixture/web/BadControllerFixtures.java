package io.yggdrasil.labs.midgard.adapter.archfixture.web;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.bind.annotation.RestControllerAdvice;

/** 仅用于验证 Controller 与异常处理器 ArchUnit 规则的负例夹具。 */
public final class BadControllerFixtures {

    private BadControllerFixtures() {}

    @RestControllerAdvice
    public static class LocalAdvice {}

    @RestController
    public static class NonEnvelopeController {

        @GetMapping("/bad")
        public String rawString() {
            return "bad";
        }
    }
}
