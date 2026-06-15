package com.qa.utils;

import com.qa.pages.DashboardPage;

import java.util.*;

/**
 * 🤖 AI Test Case Generator - Generates test cases from discoveries.
 */
public class TestCaseGenerator {
    private MemoryTracker memoryTracker;

    public TestCaseGenerator() {
        this.memoryTracker = MemoryTracker.getInstance();
    }

    /**
     * Generate test cases from page analysis
     */
    public List<TestCase> generateFromPageAnalysis(DashboardPage.PageAnalysis analysis) {
        List<TestCase> testCases = new ArrayList<>();

        // Generate tests for buttons
        if (analysis.buttons != null) {
            for (int i = 0; i < analysis.buttons.size(); i++) {
                DashboardPage.ElementInfo btn = analysis.buttons.get(i);
                testCases.add(createButtonTest(btn, i));
            }
        }

        // Generate tests for forms
        if (analysis.forms != null) {
            for (int i = 0; i < analysis.forms.size(); i++) {
                DashboardPage.ElementInfo form = analysis.forms.get(i);
                testCases.add(createFormTest(form, i));
            }
        }

        // Generate tests for inputs
        if (analysis.inputs != null) {
            testCases.add(createInputValidationTests(analysis.inputs));
        }

        // Generate positive/negative tests
        testCases.add(createPositiveTests(analysis));
        testCases.add(createNegativeTests(analysis));

        return testCases;
    }

    /**
     * Create button test
     */
    private TestCase createButtonTest(DashboardPage.ElementInfo button, int index) {
        TestCase tc = new TestCase();
        tc.id = "BTN_" + index;
        tc.module = "UI Components";
        tc.type = "positive";
        tc.description = "Click " + button.tag + " button: " + button.text;
        tc.expectedResult = "Button should be clickable and trigger expected action";
        return tc;
    }

    /**
     * Create form test
     */
    private TestCase createFormTest(DashboardPage.ElementInfo form, int index) {
        TestCase tc = new TestCase();
        tc.id = "FORM_" + index;
        tc.module = "Forms";
        tc.type = "positive";
        tc.description = "Submit form at " + form.locator;
        tc.expectedResult = "Form should submit successfully";
        return tc;
    }

    /**
     * Create input validation tests
     */
    private TestCase createInputValidationTests(List<DashboardPage.ElementInfo> inputs) {
        TestCase tc = new TestCase();
        tc.id = "INPUT_VALIDATION_001";
        tc.module = "Forms";
        tc.type = "boundary";
        tc.description = "Test all input fields with boundary values";
        tc.steps = Arrays.asList(
            "Leave all required fields empty",
            "Enter maximum length values",
            "Enter special characters",
            "Enter SQL injection patterns",
            "Enter XSS patterns"
        );
        tc.expectedResult = "Validation should catch all invalid inputs";
        return tc;
    }

    /**
     * Create positive tests
     */
    private TestCase createPositiveTests(DashboardPage.PageAnalysis analysis) {
        TestCase tc = new TestCase();
        tc.id = "POSITIVE_001";
        tc.module = "General";
        tc.type = "positive";
        tc.description = "Complete positive user journey";
        tc.steps = Arrays.asList(
            "Navigate to application",
            "Login with valid credentials",
            "Navigate through menu items",
            "Interact with visible elements",
            "Logout"
        );
        tc.expectedResult = "All actions should complete successfully";
        return tc;
    }

    /**
     * Create negative tests
     */
    private TestCase createNegativeTests(DashboardPage.PageAnalysis analysis) {
        TestCase tc = new TestCase();
        tc.id = "NEGATIVE_001";
        tc.module = "General";
        tc.type = "negative";
        tc.description = "Test error handling scenarios";
        tc.steps = Arrays.asList(
            "Enter invalid credentials",
            "Navigate to non-existent page",
            "Submit empty required forms",
            "Upload invalid file types"
        );
        tc.expectedResult = "Appropriate error messages should be displayed";
        return tc;
    }

    /**
     * Generate security tests
     */
    public List<TestCase> generateSecurityTests() {
        List<TestCase> tests = new ArrayList<>();

        TestCase xss = new TestCase();
        xss.id = "SEC_XSS_001";
        xss.module = "Security";
        xss.type = "security";
        xss.description = "XSS Prevention Test";
        xss.steps = Arrays.asList(
            "Enter <script>alert('XSS')</script> in input fields",
            "Submit forms",
            "Verify script is not executed"
        );
        xss.expectedResult = "XSS payloads should be escaped";
        tests.add(xss);

        TestCase sql = new TestCase();
        sql.id = "SEC_SQL_001";
        sql.module = "Security";
        sql.type = "security";
        sql.description = "SQL Injection Prevention Test";
        sql.steps = Arrays.asList(
            "Enter ' OR '1'='1 in login fields",
            "Submit form",
            "Verify injection is not successful"
        );
        sql.expectedResult = "SQL injection should be prevented";
        tests.add(sql);

        return tests;
    }

    /**
     * Get all generated test cases
     */
    public List<TestCase> getAllTestCases() {
        List<TestCase> allTests = new ArrayList<>();
        
        // Add security tests
        allTests.addAll(generateSecurityTests());
        
        // Add tests from memory
        for (String module : memoryTracker.memory.modules.keySet()) {
            TestCase tc = new TestCase();
            tc.id = "COVERAGE_" + module.replaceAll("\\s+", "_").toUpperCase();
            tc.module = module;
            tc.type = "coverage";
            tc.description = "Ensure full coverage for " + module;
            tc.expectedResult = "All functionality should be tested";
            allTests.add(tc);
        }

        return allTests;
    }

    /**
     * Export test cases to format
     */
    public String exportToJava(List<TestCase> testCases) {
        StringBuilder sb = new StringBuilder();
        sb.append("// Auto-generated test cases\n\n");
        
        for (TestCase tc : testCases) {
            sb.append("@Test\n");
            sb.append("public void test").append(tc.id.replaceAll("[^a-zA-Z0-9]", "_")).append("() {\n");
            sb.append("    // ").append(tc.description).append("\n");
            sb.append("    // Type: ").append(tc.type).append("\n");
            sb.append("    // Module: ").append(tc.module).append("\n");
            sb.append("}\n\n");
        }

        return sb.toString();
    }

    /**
     * Test case data class
     */
    public static class TestCase {
        public String id;
        public String module;
        public String type;
        public String description;
        public List<String> steps;
        public String expectedResult;

        @Override
        public String toString() {
            return String.format("[%s] %s - %s", id, module, description);
        }
    }
}
