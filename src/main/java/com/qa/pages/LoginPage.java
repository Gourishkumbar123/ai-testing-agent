package com.qa.pages;

import com.microsoft.playwright.*;
import com.microsoft.playwright.options.*;

/**
 * LoginPage - Page Object for authentication testing.
 * Implements security testing and validation.
 */
public class LoginPage extends BasePage {

    // Primary locators with fallbacks
    private static final String USERNAME_INPUT = 
        "#username, input[name='username'], input[id='username'], input[type='text']:first-of-type";
    private static final String PASSWORD_INPUT = 
        "#password, input[name='password'], input[id='password'], input[type='password']";
    private static final String LOGIN_BUTTON = 
        "button[type='submit'], #loginBtn, button:has-text('Login'), button:has-text('Sign in'), input[type='submit']";
    private static final String ERROR_MESSAGE = 
        ".error-message, .alert-danger, [role='alert'], .invalid-feedback, #error, .error";
    private static final String SUCCESS_MESSAGE = 
        ".success-message, .alert-success, .welcome-message";
    private static final String REMEMBER_ME = 
        "#remember, input[name='remember'], [type='checkbox']";
    private static final String FORGOT_PASSWORD = 
        "a:has-text('Forgot'), a:has-text('Password'), a:has-text('Reset')";

    public LoginPage(Page page) {
        super(page);
    }

    // ============ CORE LOGIN METHODS ============

    /**
     * Perform login with username and password
     */
    public boolean login(String username, String password) {
        try {
            log("Attempting login for user: " + username);
            
            // Clear any existing values
            clearUsername();
            clearPassword();
            
            // Enter credentials
            fillUsername(username);
            fillPassword(password);
            
            // Click login button
            clickLoginButton();
            
            // Wait for navigation or error
            waitForResponse();
            
            return !isErrorDisplayed();
        } catch (Exception e) {
            log("Login failed: " + e.getMessage());
            return false;
        }
    }

    /**
     * Login with remember me option
     */
    public boolean loginWithRememberMe(String username, String password, boolean rememberMe) {
        login(username, password);
        if (rememberMe && elementExists(REMEMBER_ME)) {
            clickWithRetry(REMEMBER_ME);
        }
        return !isErrorDisplayed();
    }

    /**
     * Fill username field
     */
    public void fillUsername(String username) {
        fillWithRetry(username, USERNAME_INPUT);
    }

    /**
     * Fill password field
     */
    public void fillPassword(String password) {
        fillWithRetry(password, PASSWORD_INPUT);
    }

    /**
     * Clear username field
     */
    public void clearUsername() {
        try {
            findElementWithFallback(USERNAME_INPUT.split(", ")).clear();
        } catch (Exception e) {
            log("Could not clear username");
        }
    }

    /**
     * Clear password field
     */
    public void clearPassword() {
        try {
            findElementWithFallback(PASSWORD_INPUT.split(", ")).clear();
        } catch (Exception e) {
            log("Could not clear password");
        }
    }

    /**
     * Click login button
     */
    public void clickLoginButton() {
        clickWithRetry(LOGIN_BUTTON.split(", "));
    }

    /**
     * Click forgot password link
     */
    public void clickForgotPassword() {
        clickWithRetry(FORGOT_PASSWORD.split(", "));
    }

    /**
     * Toggle remember me checkbox
     */
    public void toggleRememberMe() {
        clickWithRetry(REMEMBER_ME.split(", "));
    }

    // ============ VALIDATION METHODS ============

    /**
     * Check if error message is displayed
     */
    public boolean isErrorDisplayed() {
        try {
            return waitForElementVisible(new java.time.Duration(2000), ERROR_MESSAGE.split(", "));
        } catch (Exception e) {
            return false;
        }
    }

    /**
     * Get error message text
     */
    public String getErrorMessage() {
        try {
            return getText(ERROR_MESSAGE.split(", "));
        } catch (Exception e) {
            return "";
        }
    }

    /**
     * Check if success message is displayed
     */
    public boolean isSuccessDisplayed() {
        try {
            return waitForElementVisible(new java.time.Duration(2000), SUCCESS_MESSAGE.split(", "));
        } catch (Exception e) {
            return false;
        }
    }

    /**
     * Get success message text
     */
    public String getSuccessMessage() {
        try {
            return getText(SUCCESS_MESSAGE.split(", "));
        } catch (Exception e) {
            return "";
        }
    }

    /**
     * Check if login form is visible
     */
    public boolean isLoginFormVisible() {
        return elementExists(USERNAME_INPUT) && elementExists(PASSWORD_INPUT) && elementExists(LOGIN_BUTTON);
    }

    /**
     * Check if username field is visible
     */
    public boolean isUsernameFieldVisible() {
        return elementExists(USERNAME_INPUT);
    }

    /**
     * Check if password field is visible
     */
    public boolean isPasswordFieldVisible() {
        return elementExists(PASSWORD_INPUT);
    }

    // ============ SECURITY TESTING METHODS ============

    /**
     * Test for SQL injection vulnerability
     */
    public boolean testSQLInjection(String payload) {
        fillUsername(payload);
        fillPassword("test");
        clickLoginButton();
        boolean hasError = isErrorDisplayed();
        clearUsername();
        return hasError; // Should show error, not execute injection
    }

    /**
     * Test for XSS vulnerability
     */
    public boolean testXSS(String payload) {
        fillUsername(payload);
        fillPassword("test");
        clickLoginButton();
        
        // Check if script was executed (it shouldn't be)
        try {
            String pageContent = page.content();
            return !pageContent.contains("<script>") || !pageContent.contains(payload);
        } catch (Exception e) {
            return true;
        }
    }

    /**
     * Test boundary value - empty credentials
     */
    public boolean testEmptyCredentials() {
        clearUsername();
        clearPassword();
        clickLoginButton();
        return isErrorDisplayed();
    }

    /**
     * Test boundary value - very long input
     */
    public void testLongInput(String field, String longText) {
        if ("username".equals(field)) {
            fillUsername(longText);
        } else if ("password".equals(field)) {
            fillPassword(longText);
        }
    }

    /**
     * Verify session cookies are set after login
     */
    public boolean hasSessionCookies() {
        try {
            var cookies = context.cookies();
            return cookies.stream().anyMatch(c -> 
                c.name().toLowerCase().contains("session") ||
                c.name().toLowerCase().contains("token") ||
                c.name().toLowerCase().contains("auth"));
        } catch (Exception e) {
            return false;
        }
    }

    /**
     * Verify CSRF token exists in form
     */
    public boolean hasCSRFToken() {
        return elementExists("[name='_csrf'], [name='csrf'], input[type='hidden'][name*='token']");
    }

    // ============ HELPER METHODS ============

    /**
     * Wait for page response after login attempt
     */
    private void waitForResponse() {
        try {
            page.waitForLoadState(LoadState.NETWORKIDLE);
        } catch (Exception e) {
            // Ignore timeout
        }
        sleep(500);
    }

    /**
     * Get page state for debugging
     */
    public String getPageState() {
        StringBuilder state = new StringBuilder();
        state.append("URL: ").append(getCurrentUrl()).append("\n");
        state.append("Title: ").append(getTitle()).append("\n");
        state.append("Login Form Visible: ").append(isLoginFormVisible()).append("\n");
        state.append("Error Displayed: ").append(isErrorDisplayed()).append("\n");
        if (isErrorDisplayed()) {
            state.append("Error Message: ").append(getErrorMessage()).append("\n");
        }
        return state.toString();
    }
}
