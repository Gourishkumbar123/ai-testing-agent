package com.qa.auth;

import com.qa.pages.VatechLoginPage;
import com.qa.utils.BaseTest;

import org.testng.Assert;
import org.testng.annotations.*;

/**
 * VATECH Application Login Tests
 */
public class VatechLoginTests extends BaseTest {
    private VatechLoginPage loginPage;

    @BeforeMethod
    public void setUpPage() {
        loginPage = new VatechLoginPage(page);
        page.goto("https://work-1-scnsehrsrjixrdrn.prod-runtime.all-hands.dev:12000");
    }

    @Test(description = "VATECH - Verify login page loads")
    public void testVatechLoginPageLoads() {
        Assert.assertTrue(loginPage.isLoginFormVisible(), "Login form should be visible");
    }

    @Test(description = "VATECH - Test login with sample credentials")
    public void testVatechLogin() {
        boolean result = loginPage.login("admin", "admin123");
        System.out.println("[VATECH] Login result: " + result);
    }

    @Test(description = "VATECH - Verify error handling")
    public void testVatechErrorHandling() {
        loginPage.login("invalid", "invalid");
        Assert.assertTrue(loginPage.isErrorDisplayed() || !loginPage.isLoginFormVisible());
    }
}
