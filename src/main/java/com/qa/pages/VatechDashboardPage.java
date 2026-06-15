package com.qa.pages;

import com.microsoft.playwright.*;

/**
 * VatechDashboardPage - Specific implementation for VATECH application.
 */
public class VatechDashboardPage extends BasePage {

    private static final String SIDEBAR_MENU = ".sidebar-nav, nav.menu, [role='navigation']";
    private static final String USER_PROFILE = ".user-profile, .profile-menu, [aria-label='User menu']";
    private static final String LOGOUT_BTN = "button:has-text('Logout'), a:has-text('Logout'), [href*='logout']";

    public VatechDashboardPage(Page page) {
        super(page);
    }

    public boolean isLoggedIn() {
        return elementExists(USER_PROFILE);
    }

    public String getUserName() {
        return getText(USER_PROFILE);
    }

    public void logout() {
        if (elementExists(LOGOUT_BTN)) {
            clickWithRetry(LOGOUT_BTN.split(", "));
        }
    }
}
