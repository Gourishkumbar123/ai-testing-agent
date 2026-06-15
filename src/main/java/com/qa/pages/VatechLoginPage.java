package com.qa.pages;

import com.microsoft.playwright.*;
import com.microsoft.playwright.options.*;

/**
 * VatechLoginPage - Specific implementation for VATECH application.
 */
public class VatechLoginPage extends BasePage {

    private static final String USERNAME_INPUT = "#userName, input[id='userName'], input[name='userName']";
    private static final String PASSWORD_INPUT = "#password, input[id='password'], input[name='password']";
    private static final String LOGIN_BUTTON = "#loginBtn, button:has-text('Login'), button:has-text('로그인')";
    private static final String ERROR_MESSAGE = ".alert-danger, .error-message, [role='alert']";
    private static final String LANGUAGE_SELECT = "#language, select[name='language']";

    public VatechLoginPage(Page page) {
        super(page);
    }

    public boolean login(String username, String password) {
        fillWithRetry(username, USERNAME_INPUT);
        fillWithRetry(password, PASSWORD_INPUT);
        clickWithRetry(LOGIN_BUTTON);
        waitForLoadState(LoadState.NETWORKIDLE);
        return !isErrorDisplayed();
    }

    public void selectLanguage(String language) {
        if (elementExists(LANGUAGE_SELECT)) {
            selectOptionByLabel(language, LANGUAGE_SELECT);
        }
    }

    public boolean isErrorDisplayed() {
        return elementExists(ERROR_MESSAGE);
    }

    public String getErrorMessage() {
        return getText(ERROR_MESSAGE);
    }
}
