package com.qa.utils;

import com.microsoft.playwright.*;
import com.microsoft.playwright.options.*;
import com.qa.config.TestConfig;

import java.nio.file.*;
import java.util.*;

/**
 * 🎬 Playwright Setup - Browser management and initialization.
 */
public class PlaywrightSetup {
    private static PlaywrightSetup instance;
    private Playwright playwright;
    private Browser browser;
    private BrowserContext context;
    private TestConfig config;

    private PlaywrightSetup() {
        this.config = TestConfig.getInstance();
    }

    public static synchronized PlaywrightSetup getInstance() {
        if (instance == null) {
            instance = new PlaywrightSetup();
        }
        return instance;
    }

    /**
     * Initialize Playwright
     */
    public Playwright initPlaywright() {
        if (playwright == null) {
            playwright = Playwright.create();
            System.out.println("[PlaywrightSetup] Playwright initialized");
        }
        return playwright;
    }

    /**
     * Launch browser
     */
    public Browser launchBrowser() {
        if (browser == null) {
            String browserType = config.getBrowser().toLowerCase();
            
            BrowserType type = switch (browserType) {
                case "firefox" -> playwright.firefox();
                case "webkit" -> playwright.webkit();
                default -> playwright.chromium();
            };

            browser = type.launch(new BrowserType.LaunchOptions()
                .setHeadless(config.isHeadless())
                .setArgs(getBrowserArgs()));

            System.out.println("[PlaywrightSetup] Browser launched: " + browserType);
        }
        return browser;
    }

    /**
     * Create new browser context
     */
    public BrowserContext createContext() {
        if (context == null) {
            Browser.NewContextOptions options = new Browser.NewContextOptions()
                .setViewportSize(1920, 1080)
                .setIgnoreHTTPSErrors(true);

            context = browser.newContext(options);
            System.out.println("[PlaywrightSetup] Context created");
        }
        return context;
    }

    /**
     * Create new page
     */
    public Page createPage() {
        BrowserContext ctx = createContext();
        Page page = ctx.newPage();
        System.out.println("[PlaywrightSetup] New page created");
        return page;
    }

    /**
     * Close browser
     */
    public void close() {
        try {
            if (context != null) {
                context.close();
                context = null;
            }
            if (browser != null) {
                browser.close();
                browser = null;
            }
            if (playwright != null) {
                playwright.close();
                playwright = null;
            }
            System.out.println("[PlaywrightSetup] Browser closed");
        } catch (Exception e) {
            System.out.println("[PlaywrightSetup] Error closing browser: " + e.getMessage());
        }
    }

    /**
     * Get browser arguments for stability
     */
    private List<String> getBrowserArgs() {
        return List.of(
            "--disable-blink-features=AutomationControlled",
            "--no-sandbox",
            "--disable-setuid-sandbox",
            "--disable-dev-shm-usage",
            "--disable-accelerated-2d-canvas",
            "--disable-gpu"
        );
    }

    /**
     * Install browsers
     */
    public static void installBrowsers() {
        try (Playwright pw = Playwright.create()) {
            System.out.println("Installing browsers...");
            pw.chromium().install();
            pw.firefox().install();
            pw.webkit().install();
            System.out.println("Browsers installed successfully!");
        } catch (Exception e) {
            System.out.println("Error installing browsers: " + e.getMessage());
        }
    }

    /**
     * Get page with storage state (for authenticated sessions)
     */
    public Page createPageWithStorageState(String storageStatePath) {
        try {
            BrowserContext ctx = browser.newContext(new Browser.NewContextOptions()
                .setViewportSize(1920, 1080)
                .setStorageStatePath(Path.of(storageStatePath)));
            return ctx.newPage();
        } catch (Exception e) {
            return createPage();
        }
    }

    /**
     * Save storage state for authentication reuse
     */
    public void saveStorageState(String storageStatePath) {
        try {
            Path path = Path.of(storageStatePath);
            path.getParent().toFile().mkdirs();
            context.storageState(new BrowserContext.StorageStateOptions()
                .setPath(path));
            System.out.println("[PlaywrightSetup] Storage state saved to: " + storageStatePath);
        } catch (Exception e) {
            System.out.println("[PlaywrightSetup] Error saving storage state: " + e.getMessage());
        }
    }
}
