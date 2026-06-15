package com.qa.utils;

import com.microsoft.playwright.*;
import com.qa.config.TestConfig;
import com.qa.pages.*;

import org.testng.annotations.*;

/**
 * BaseTest - Foundation for all test classes.
 * Provides browser setup, page objects, and common utilities.
 */
public class BaseTest {
    protected Playwright playwright;
    protected Browser browser;
    protected BrowserContext context;
    protected Page page;
    protected TestConfig config;

    // Page Objects
    protected LoginPage loginPage;
    protected DashboardPage dashboardPage;

    @BeforeClass
    public void setUpClass() {
        config = TestConfig.getInstance();
        playwright = Playwright.create();
    }

    @BeforeMethod
    public void setUp() {
        // Launch browser
        String browserType = config.getBrowser().toLowerCase();
        BrowserType type = switch (browserType) {
            case "firefox" -> playwright.firefox();
            case "webkit" -> playwright.webkit();
            default -> playwright.chromium();
        };

        browser = type.launch(new BrowserType.LaunchOptions()
            .setHeadless(config.isHeadless()));

        // Create context
        context = browser.newContext(new Browser.NewContextOptions()
            .setViewportSize(1920, 1080)
            .setIgnoreHTTPSErrors(true));

        // Create page
        page = context.newPage();

        // Initialize page objects
        loginPage = new LoginPage(page);
        dashboardPage = new DashboardPage(page);
        
        // Set context for session cookie access
        loginPage.setContext(context);

        System.out.println("[BaseTest] Browser setup complete");
    }

    @AfterMethod
    public void tearDown() {
        if (browser != null) {
            browser.close();
        }
    }

    @AfterClass
    public void tearDownClass() {
        if (playwright != null) {
            playwright.close();
        }
    }

    // ============ HELPER METHODS ============

    /**
     * Navigate to base URL
     */
    protected void navigateToBaseUrl() {
        page.goto(config.getBaseUrl());
    }

    /**
     * Take screenshot on failure
     */
    protected String takeScreenshotOnFailure(String testName) {
        try {
            java.nio.file.Path path = java.nio.file.Paths.get("test-output/screenshots/" + testName + ".png");
            path.getParent().toFile().mkdirs();
            page.screenshot(new Page.ScreenshotOptions().setPath(path));
            return path.toString();
        } catch (Exception e) {
            return null;
        }
    }

    /**
     * Get page title
     */
    protected String getPageTitle() {
        return page.title();
    }

    /**
     * Get current URL
     */
    protected String getCurrentUrl() {
        return page.url();
    }

    /**
     * Wait for load state
     */
    protected void waitForLoadState() {
        page.waitForLoadState(LoadState.NETWORKIDLE);
    }

    /**
     * Login with credentials
     */
    protected boolean login(String username, String password) {
        navigateToBaseUrl();
        return loginPage.login(username, password);
    }

    /**
     * Check if logged in
     */
    protected boolean isLoggedIn() {
        return dashboardPage.isLoggedIn();
    }

    /**
     * Logout
     */
    protected void logout() {
        dashboardPage.logout();
    }

    /**
     * Get memory tracker instance
     */
    protected MemoryTracker getMemoryTracker() {
        return MemoryTracker.getInstance();
    }
}
