package com.qa.auth;

import com.qa.pages.VatechLoginPage;
import com.qa.utils.BaseTest;
import com.qa.config.TestConfig;

import org.testng.Assert;
import org.testng.annotations.*;

/**
 * VATECH Application Login Tests
 * Tests the multi-step login flow: Mobile → Password → Profile Selection
 */
public class VatechLoginTests extends BaseTest {
    private VatechLoginPage loginPage;
    private TestConfig config;

    @BeforeMethod
    public void setUpPage() {
        loginPage = new VatechLoginPage(page);
        config = TestConfig.getInstance();
        page.goto(config.getBaseUrl());
    }

    @Test(description = "VATECH - Verify login page loads correctly")
    public void testVatechLoginPageLoads() {
        System.out.println("[VATECH] Testing login page load...");
        Assert.assertTrue(page.url().contains("login") || page.url().equals(config.getBaseUrl()), 
            "Should be on login page");
        System.out.println("[VATECH] Login page loaded successfully");
    }

    @Test(description = "VATECH - Test successful login with valid credentials")
    public void testVatechSuccessfulLogin() {
        String mobile = config.getProperty("test.user.mobile", "8147429806");
        String password = config.getProperty("test.user.password", "Vatech@123");
        
        System.out.println("[VATECH] Testing successful login with mobile: " + mobile);
        boolean result = loginPage.login(mobile, password);
        
        System.out.println("[VATECH] Login result: " + result);
        Assert.assertTrue(result, "Login should succeed with valid credentials");
        Assert.assertTrue(page.url().contains("dashboard"), "Should redirect to dashboard after login");
        
        // Record in memory
        getMemoryTracker().recordModuleTest("Authentication", 1, 
            java.util.Arrays.asList("login", "profile_selection"));
    }

    @Test(description = "VATECH - Test login with invalid credentials")
    public void testVatechLoginWithInvalidCredentials() {
        System.out.println("[VATECH] Testing login with invalid credentials...");
        
        // Enter invalid mobile
        loginPage.login("9999999999", "wrongpassword");
        
        // Should either show error or remain on login page
        boolean isErrorOrNotLoggedIn = loginPage.isErrorDisplayed() || !page.url().contains("dashboard");
        System.out.println("[VATECH] Error displayed or not logged in: " + isErrorOrNotLoggedIn);
        
        getMemoryTracker().recordModuleTest("Authentication - Negative", 1, 
            java.util.Arrays.asList("invalid_login"));
    }

    @Test(description = "VATECH - Test navigation back from password page")
    public void testNavigationBack() {
        String mobile = config.getProperty("test.user.mobile", "8147429806");
        
        System.out.println("[VATECH] Testing back navigation...");
        
        // Enter mobile and click next
        if (loginPage.elementExists("input[placeholder*='9900990099']")) {
            loginPage.fillWithRetry(mobile, "input[placeholder*='9900990099']");
            loginPage.clickWithRetry("button:has-text('Next')");
            page.waitForTimeout(1000);
        }
        
        // Go back
        loginPage.goBack();
        page.waitForTimeout(500);
        
        // Should be back on mobile input page
        boolean onMobilePage = loginPage.elementExists("input[placeholder*='9900990099']");
        System.out.println("[VATECH] Back on mobile page: " + onMobilePage);
    }

    @AfterClass
    public void recordTestResults() {
        System.out.println("[VATECH] Login tests completed");
    }
}
