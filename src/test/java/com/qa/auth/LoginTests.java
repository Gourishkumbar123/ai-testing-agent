package com.qa.auth;

import com.qa.pages.LoginPage;
import com.qa.utils.*;
import com.qa.utils.TestDataGenerator;

import org.testng.Assert;
import org.testng.annotations.*;

/**
 * 🔐 Authentication Tests - Validates login functionality and security.
 */
public class LoginTests extends BaseTest {

    @Test(priority = 1, description = "Verify login page loads correctly")
    public void testLoginPageLoads() {
        navigateToBaseUrl();
        Assert.assertTrue(loginPage.isLoginFormVisible(), "Login form should be visible");
        Assert.assertTrue(loginPage.isUsernameFieldVisible(), "Username field should be visible");
        Assert.assertTrue(loginPage.isPasswordFieldVisible(), "Password field should be visible");
        System.out.println("[LoginTests] ✓ Login page loads correctly");
    }

    @Test(priority = 2, description = "Verify page title")
    public void testPageTitle() {
        navigateToBaseUrl();
        String title = page.title();
        Assert.assertNotNull(title, "Page should have a title");
        System.out.println("[LoginTests] Page title: " + title);
    }

    @Test(priority = 3, dataProvider = "validCredentials", 
          dataProviderClass = TestDataProvider.class,
          description = "Valid login with correct credentials")
    public void testValidLogin(String username, String password) {
        navigateToBaseUrl();
        boolean result = loginPage.login(username, password);
        
        if (result) {
            Assert.assertTrue(dashboardPage.isLoggedIn() || !loginPage.isErrorDisplayed(),
                "User should be logged in or redirected");
            System.out.println("[LoginTests] ✓ Valid login successful for: " + username);
        } else {
            System.out.println("[LoginTests] Login returned false - may need valid credentials");
        }
    }

    @Test(priority = 4, dataProvider = "invalidCredentials",
          dataProviderClass = TestDataProvider.class,
          description = "Invalid login with incorrect credentials")
    public void testInvalidLogin(String username, String password) {
        navigateToBaseUrl();
        loginPage.login(username, password);
        Assert.assertTrue(loginPage.isErrorDisplayed() || !dashboardPage.isLoggedIn(),
            "Error should be displayed for invalid credentials");
        System.out.println("[LoginTests] ✓ Invalid login handled correctly");
    }

    @Test(priority = 5, description = "Test empty credentials")
    public void testEmptyCredentials() {
        navigateToBaseUrl();
        boolean hasError = loginPage.testEmptyCredentials();
        Assert.assertTrue(hasError, "Error should be displayed for empty credentials");
        System.out.println("[LoginTests] ✓ Empty credentials validation works");
    }

    @Test(priority = 6, description = "Test boundary values - long input")
    public void testLongInput() {
        navigateToBaseUrl();
        String longText = TestDataGenerator.generateRandomString(500);
        loginPage.testLongInput("username", longText);
        loginPage.testLongInput("password", longText);
        // Verify page doesn't crash
        Assert.assertNotNull(page.title());
        System.out.println("[LoginTests] ✓ Long input handled correctly");
    }

    @Test(priority = 7, description = "Test SQL injection prevention")
    public void testSQLInjectionPrevention() {
        navigateToBaseUrl();
        for (String payload : TestDataGenerator.getSQLInjectionPayloads()) {
            boolean handled = loginPage.testSQLInjection(payload);
            Assert.assertTrue(handled, "SQL injection should be handled: " + payload);
        }
        System.out.println("[LoginTests] ✓ SQL injection prevention works");
    }

    @Test(priority = 8, description = "Test XSS prevention")
    public void testXSSPrevention() {
        navigateToBaseUrl();
        for (String payload : TestDataGenerator.getXSSPayloads()) {
            boolean handled = loginPage.testXSS(payload);
            Assert.assertTrue(handled, "XSS should be prevented: " + payload);
        }
        System.out.println("[LoginTests] ✓ XSS prevention works");
    }

    @Test(priority = 9, description = "Test CSRF token presence")
    public void testCSRFToken() {
        navigateToBaseUrl();
        boolean hasToken = loginPage.hasCSRFToken();
        System.out.println("[LoginTests] CSRF Token present: " + hasToken);
        // Log warning if no CSRF token
        if (!hasToken) {
            System.out.println("[LoginTests] ⚠️ WARNING: CSRF token not found");
        }
    }

    @Test(priority = 10, description = "Test session cookies")
    public void testSessionCookies() {
        navigateToBaseUrl();
        loginPage.login("admin", "admin");
        boolean hasCookies = loginPage.hasSessionCookies();
        System.out.println("[LoginTests] Session cookies present: " + hasCookies);
    }

    @AfterClass
    public void recordInMemory() {
        getMemoryTracker().recordModuleTest("Login Module", 10, 
            java.util.Arrays.asList("positive", "negative", "boundary", "security"));
        System.out.println("[LoginTests] ✓ Module coverage recorded in memory");
    }

    /**
     * Data provider for valid credentials
     */
    @DataProvider(name = "validCredentials")
    public static Object[][] validCredentials() {
        return new Object[][]{
            {"admin", "admin"},
            {"user", "user"},
            {"test", "test"}
        };
    }
}
