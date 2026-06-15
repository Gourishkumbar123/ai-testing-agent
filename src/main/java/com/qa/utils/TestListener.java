package com.qa.utils;

import org.testng.*;
import java.text.SimpleDateFormat;
import java.util.Date;

/**
 * 📝 TestNG Listener for custom reporting.
 */
public class TestListener implements ITestListener {

    @Override
    public void onTestStart(ITestResult result) {
        System.out.println("[TestListener] ▶ Starting: " + result.getMethod().getMethodName());
    }

    @Override
    public void onTestSuccess(ITestResult result) {
        System.out.println("[TestListener] ✓ PASSED: " + result.getMethod().getMethodName());
    }

    @Override
    public void onTestFailure(ITestResult result) {
        System.out.println("[TestListener] ✗ FAILED: " + result.getMethod().getMethodName());
        System.out.println("[TestListener]   Error: " + result.getThrowable().getMessage());
    }

    @Override
    public void onTestSkipped(ITestResult result) {
        System.out.println("[TestListener] ⊘ SKIPPED: " + result.getMethod().getMethodName());
    }

    @Override
    public void onStart(ITestContext context) {
        System.out.println("[TestListener] ═════════════════════════════════════════");
        System.out.println("[TestListener] Starting Test Suite: " + context.getName());
        System.out.println("[TestListener] Started at: " + new SimpleDateFormat("yyyy-MM-dd HH:mm:ss").format(new Date()));
        System.out.println("[TestListener] ═════════════════════════════════════════");
    }

    @Override
    public void onFinish(ITestContext context) {
        System.out.println("[TestListener] ═════════════════════════════════════════");
        System.out.println("[TestListener] Suite Finished: " + context.getName());
        System.out.println("[TestListener] Total Tests: " + context.getAllTestMethods().length);
        System.out.println("[TestListener] Passed: " + context.getPassedTests().size());
        System.out.println("[TestListener] Failed: " + context.getFailedTests().size());
        System.out.println("[TestListener] Skipped: " + context.getSkippedTests().size());
        System.out.println("[TestListener] ═════════════════════════════════════════");
    }
}
