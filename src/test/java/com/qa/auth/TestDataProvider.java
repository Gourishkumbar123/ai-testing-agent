package com.qa.auth;

import com.qa.utils.TestDataGenerator;
import org.testng.annotations.DataProvider;

/**
 * Test Data Provider for authentication tests.
 */
public class TestDataProvider {

    @DataProvider(name = "invalidCredentials")
    public static Object[][] invalidCredentials() {
        return new Object[][]{
            {"", ""},
            {"admin", "wrongpass"},
            {"wronguser", "admin"},
            {"'", "'"},
            {"admin", ""},
            {"", "admin"},
            {"<script>alert('xss')</script>", "test"},
            {"' OR '1'='1", "anything"}
        };
    }

    @DataProvider(name = "boundaryValues")
    public static Object[][] boundaryValues() {
        return new Object[][]{
            {TestDataGenerator.generateRandomString(1)},
            {TestDataGenerator.generateRandomString(50)},
            {TestDataGenerator.generateRandomString(255)},
            {TestDataGenerator.generateRandomString(500)}
        };
    }

    @DataProvider(name = "invalidEmails")
    public static Object[][] invalidEmails() {
        return new Object[][]{
            {"notanemail"},
            {"@nodomain.com"},
            {"spaces in@email.com"},
            {""}
        };
    }
}
