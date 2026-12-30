---
name: junit5-mockito-unit
description: Generates isolated developer unit tests in Java 17 using JUnit 5, Mockito, and AssertJ.
---

# JUnit 5 + Mockito Unit Test Skill

## Rules
1. **Structure:** Follow Arrange-Act-Assert (`// Given`, `// When`, `// Then`) in every `@Test` method.
2. **Isolation:** Annotate test classes with `@ExtendWith(MockitoExtension.class)` and mock external dependencies with `@Mock` and `@InjectMocks`.
3. **Edge Cases:** Test null inputs, empty collections, boundary numbers, and expected exceptions (`assertThatThrownBy(...)`).
4. **Fidelity:** Call only real methods and constructors verified in `SOURCE FILE`.