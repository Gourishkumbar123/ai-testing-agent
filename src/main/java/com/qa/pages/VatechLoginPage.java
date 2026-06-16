package com.qa.pages;

import com.microsoft.playwright.*;
import com.microsoft.playwright.options.*;

/**
 * VatechLoginPage - Specific implementation for VATECH application.
 * Handles multi-step login: Mobile → Password → Profile Selection
 */
public class VatechLoginPage extends BasePage {

    // Mobile/Email input page
    private static final String MOBILE_INPUT = "input[placeholder*='9900990099'], input[placeholder='Enter Phone Number']";
    private static final String NEXT_BUTTON = "button:has-text('Next')";
    
    // Password page
    private static final String PASSWORD_INPUT = "input[placeholder='Enter Password']";
    private static final String SIGN_IN_BUTTON = "button:has-text('Sign In')";
    
    // Multi-profile page
    private static final String PROFILE_SELECTOR = "li, [role='option'], div:has-text('QC - Demo')";
    
    // Common elements
    private static final String ERROR_MESSAGE = ".alert-danger, .error-message, [role='alert'], div:has-text('error')";
    private static final String BACK_BUTTON = "button:has-text('Back')";
    private static final String LANGUAGE_SELECT = "#language, select[name='language']";

    public VatechLoginPage(Page page) {
        super(page);
    }

    /**
     * Complete login with mobile number and password
     * Handles the 3-step login flow: mobile → password → profile
     */
    public boolean login(String mobile, String password) {
        try {
            // Step 1: Enter mobile number
            System.out.println("[VatechLogin] Step 1: Entering mobile number");
            if (elementExists(MOBILE_INPUT)) {
                fillWithRetry(mobile, MOBILE_INPUT);
                clickWithRetry(NEXT_BUTTON);
                waitForLoadState(LoadState.NETWORKIDLE);
                page.waitForTimeout(1000);
            }
            
            // Step 2: Enter password
            System.out.println("[VatechLogin] Step 2: Entering password");
            if (elementExists(PASSWORD_INPUT)) {
                fillWithRetry(password, PASSWORD_INPUT);
                clickWithRetry(SIGN_IN_BUTTON);
                waitForLoadState(LoadState.NETWORKIDLE);
                page.waitForTimeout(1000);
            }
            
            // Step 3: Select profile (if multi-profile page)
            System.out.println("[VatechLogin] Step 3: Selecting profile");
            if (page.url().contains("multiprofilepage")) {
                // Select first available profile
                try {
                    page.click("li:first-child, [role='option']:first-child, div:has-text('QC - Demo')");
                    waitForLoadState(LoadState.NETWORKIDLE);
                } catch (Exception e) {
                    System.out.println("[VatechLogin] Profile selection: " + e.getMessage());
                }
            }
            
            return !isErrorDisplayed();
        } catch (Exception e) {
            System.out.println("[VatechLogin] Login failed: " + e.getMessage());
            return false;
        }
    }

    /**
     * Login with specific profile selection
     */
    public boolean loginWithProfile(String mobile, String password, String profileName) {
        try {
            // Step 1: Enter mobile number
            if (elementExists(MOBILE_INPUT)) {
                fillWithRetry(mobile, MOBILE_INPUT);
                clickWithRetry(NEXT_BUTTON);
                waitForLoadState(LoadState.NETWORKIDLE);
                page.waitForTimeout(1000);
            }
            
            // Step 2: Enter password
            if (elementExists(PASSWORD_INPUT)) {
                fillWithRetry(password, PASSWORD_INPUT);
                clickWithRetry(SIGN_IN_BUTTON);
                waitForLoadState(LoadState.NETWORKIDLE);
                page.waitForTimeout(1000);
            }
            
            // Step 3: Select specific profile
            if (page.url().contains("multiprofilepage")) {
                page.click("div:has-text('" + profileName + "')");
                waitForLoadState(LoadState.NETWORKIDLE);
            }
            
            return !isErrorDisplayed();
        } catch (Exception e) {
            System.out.println("[VatechLogin] Login with profile failed: " + e.getMessage());
            return false;
        }
    }

    /**
     * Check if on login page
     */
    public boolean isOnLoginPage() {
        return page.url().contains("login") && !isLoggedIn();
    }

    /**
     * Check if error is displayed
     */
    public boolean isErrorDisplayed() {
        return elementExists(ERROR_MESSAGE);
    }

    /**
     * Get error message text
     */
    public String getErrorMessage() {
        return getText(ERROR_MESSAGE);
    }

    /**
     * Go back to previous step
     */
    public void goBack() {
        if (elementExists(BACK_BUTTON)) {
            clickWithRetry(BACK_BUTTON);
        }
    }

    /**
     * Check if logged in (dashboard loaded)
     */
    public boolean isLoggedIn() {
        return page.url().contains("dashboard");
    }

    /**
     * Select language if available
     */
    public void selectLanguage(String language) {
        if (elementExists(LANGUAGE_SELECT)) {
            selectOptionByLabel(language, LANGUAGE_SELECT);
        }
    }
}
