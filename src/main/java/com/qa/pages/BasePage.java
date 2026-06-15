package com.qa.pages;

import com.microsoft.playwright.*;
import com.microsoft.playwright.options.*;
import com.qa.config.TestConfig;

import java.nio.file.Path;
import java.time.Duration;
import java.util.*;
import java.util.function.Supplier;

/**
 * BasePage - Foundation for all Page Objects with Self-Healing Locator Engine.
 * Provides intelligent element discovery and fallback strategies.
 */
public abstract class BasePage {
    protected Page page;
    protected Playwright playwright;
    protected BrowserContext context;
    protected TestConfig config;
    
    public void setContext(BrowserContext ctx) {
        this.context = ctx;
    }

    // Self-healing locator strategies
    private static final int MAX_RETRY_ATTEMPTS = 3;
    private static final Duration RETRY_DELAY = Duration.ofMillis(500);

    // Discovered elements cache for the page
    protected Map<String, List<Locator>> discoveredElements = new HashMap<>();

    public BasePage(Page page) {
        this.page = page;
        this.config = TestConfig.getInstance();
    }

    /**
     * Navigate to a specific URL
     */
    public void navigate(String url) {
        page.navigate(url);
        log("Navigated to: " + url);
    }

    /**
     * Navigate to base URL
     */
    public void navigateToBaseUrl() {
        navigate(config.getBaseUrl());
    }

    /**
     * Get current URL
     */
    public String getCurrentUrl() {
        return page.url();
    }

    /**
     * Get page title
     */
    public String getTitle() {
        return page.title();
    }

    /**
     * Self-healing locator with multiple fallback strategies.
     * Tries primary locator, then falls back to alternatives.
     */
    protected Locator findElementWithFallback(String... locators) {
        List<String> errors = new ArrayList<>();
        
        for (String locator : locators) {
            try {
                Locator element = page.locator(locator).first();
                if (element.isVisible(Duration.ofMillis(1000))) {
                    return element;
                }
            } catch (Exception e) {
                errors.add(locator + ": " + e.getMessage());
            }
        }

        // If no locator worked, return the first one (will throw proper error)
        return page.locator(locators[0]);
    }

    /**
     * Click with self-healing - retries on stale element
     */
    protected void clickWithRetry(String... locators) {
        for (int i = 0; i < MAX_RETRY_ATTEMPTS; i++) {
            try {
                Locator element = findElementWithFallback(locators);
                element.click();
                log("Clicked element: " + locators[0]);
                return;
            } catch (PlaywrightException e) {
                if (i == MAX_RETRY_ATTEMPTS - 1) throw e;
                sleep(RETRY_DELAY.toMillis());
            }
        }
    }

    /**
     * Fill input with self-healing
     */
    protected void fillWithRetry(String text, String... locators) {
        for (int i = 0; i < MAX_RETRY_ATTEMPTS; i++) {
            try {
                Locator element = findElementWithFallback(locators);
                element.fill(text);
                log("Filled: " + text + " in " + locators[0]);
                return;
            } catch (PlaywrightException e) {
                if (i == MAX_RETRY_ATTEMPTS - 1) throw e;
                sleep(RETRY_DELAY.toMillis());
            }
        }
    }

    /**
     * Type text character by character (like human typing)
     */
    protected void typeWithHumanDelay(String text, String... locators) {
        Locator element = findElementWithFallback(locators);
        element.clear();
        element.type(text, new Locator.TypeOptions().setDelay(50));
        log("Typed: " + text);
    }

    /**
     * Wait for element to be visible
     */
    protected boolean waitForElementVisible(Duration timeout, String... locators) {
        try {
            Locator element = findElementWithFallback(locators);
            return element.isVisible(timeout);
        } catch (Exception e) {
            log("Element not visible: " + locators[0]);
            return false;
        }
    }

    /**
     * Wait for element to be clickable
     */
    protected boolean waitForElementClickable(Duration timeout, String... locators) {
        try {
            Locator element = findElementWithFallback(locators);
            return element.isEnabled(timeout);
        } catch (Exception e) {
            return false;
        }
    }

    /**
     * Check if element exists on page
     */
    protected boolean elementExists(String locator) {
        try {
            return page.locator(locator).count() > 0;
        } catch (Exception e) {
            return false;
        }
    }

    /**
     * Get text content of element
     */
    protected String getText(String... locators) {
        Locator element = findElementWithFallback(locators);
        return element.textContent();
    }

    /**
     * Get attribute value
     */
    protected String getAttribute(String attribute, String... locators) {
        Locator element = findElementWithFallback(locators);
        return element.getAttribute(attribute);
    }

    /**
     * Check if element is checked/selected
     */
    protected boolean isChecked(String... locators) {
        Locator element = findElementWithFallback(locators);
        return element.isChecked();
    }

    /**
     * Select option by value
     */
    protected void selectOptionByValue(String value, String... locators) {
        Locator element = findElementWithFallback(locators);
        element.selectOption(value);
        log("Selected option: " + value);
    }

    /**
     * Select option by label
     */
    protected void selectOptionByLabel(String label, String... locators) {
        Locator element = findElementWithFallback(locators);
        element.selectOption(new SelectOption().setLabel(label));
        log("Selected option by label: " + label);
    }

    // ============ AI EXPLORATORY TESTING METHODS ============

    /**
     * Discover all interactive elements on the page (AI-driven)
     */
    public Map<String, List<ElementInfo>> discoverInteractiveElements() {
        Map<String, List<ElementInfo>> elements = new HashMap<>();

        // Discover buttons
        elements.put("buttons", discoverButtons());
        
        // Discover links
        elements.put("links", discoverLinks());
        
        // Discover inputs
        elements.put("inputs", discoverInputs());
        
        // Discover dropdowns
        elements.put("dropdowns", discoverDropdowns());
        
        // Discover tables
        elements.put("tables", discoverTables());
        
        // Discover forms
        elements.put("forms", discoverForms());

        log("Discovered " + elements.values().stream().mapToInt(List::size).sum() + " interactive elements");
        return elements;
    }

    /**
     * Discover all buttons on the page
     */
    public List<ElementInfo> discoverButtons() {
        List<ElementInfo> buttons = new ArrayList<>();
        
        try {
            for (Locator btn : page.locator("button, [role='button'], input[type='submit'], input[type='button']").all()) {
                ElementInfo info = new ElementInfo();
                info.tag = btn.getAttribute("role") != null ? btn.getAttribute("role") : "button";
                info.text = btn.textContent();
                info.locator = getLocatorString(btn);
                info.isVisible = btn.isVisible();
                buttons.add(info);
            }
        } catch (Exception e) {
            log("Error discovering buttons: " + e.getMessage());
        }
        
        return buttons;
    }

    /**
     * Discover all links on the page
     */
    public List<ElementInfo> discoverLinks() {
        List<ElementInfo> links = new ArrayList<>();
        
        try {
            for (Locator link : page.locator("a[href]").all()) {
                ElementInfo info = new ElementInfo();
                info.tag = "a";
                info.text = link.textContent();
                info.locator = getLocatorString(link);
                info.href = link.getAttribute("href");
                info.isVisible = link.isVisible();
                links.add(info);
            }
        } catch (Exception e) {
            log("Error discovering links: " + e.getMessage());
        }
        
        return links;
    }

    /**
     * Discover all input fields
     */
    public List<ElementInfo> discoverInputs() {
        List<ElementInfo> inputs = new ArrayList<>();
        
        try {
            for (Locator input : page.locator("input, textarea, [contenteditable]").all()) {
                ElementInfo info = new ElementInfo();
                info.tag = input.getAttribute("type") != null ? input.getAttribute("type") : "text";
                info.name = input.getAttribute("name");
                info.placeholder = input.getAttribute("placeholder");
                info.locator = getLocatorString(input);
                info.isVisible = input.isVisible();
                inputs.add(info);
            }
        } catch (Exception e) {
            log("Error discovering inputs: " + e.getMessage());
        }
        
        return inputs;
    }

    /**
     * Discover all dropdowns
     */
    public List<ElementInfo> discoverDropdowns() {
        List<ElementInfo> dropdowns = new ArrayList<>();
        
        try {
            for (Locator select : page.locator("select").all()) {
                ElementInfo info = new ElementInfo();
                info.tag = "select";
                info.name = select.getAttribute("name");
                info.locator = getLocatorString(select);
                info.isVisible = select.isVisible();
                dropdowns.add(info);
            }
        } catch (Exception e) {
            log("Error discovering dropdowns: " + e.getMessage());
        }
        
        return dropdowns;
    }

    /**
     * Discover all tables
     */
    public List<ElementInfo> discoverTables() {
        List<ElementInfo> tables = new ArrayList<>();
        
        try {
            for (Locator table : page.locator("table").all()) {
                ElementInfo info = new ElementInfo();
                info.tag = "table";
                info.rows = table.locator("tr").count();
                info.columns = table.locator("th").count();
                info.locator = getLocatorString(table);
                info.isVisible = table.isVisible();
                tables.add(info);
            }
        } catch (Exception e) {
            log("Error discovering tables: " + e.getMessage());
        }
        
        return tables;
    }

    /**
     * Discover all forms
     */
    public List<ElementInfo> discoverForms() {
        List<ElementInfo> forms = new ArrayList<>();
        
        try {
            for (Locator form : page.locator("form").all()) {
                ElementInfo info = new ElementInfo();
                info.tag = "form";
                info.action = form.getAttribute("action");
                info.method = form.getAttribute("method");
                info.locator = getLocatorString(form);
                info.isVisible = form.isVisible();
                forms.add(info);
            }
        } catch (Exception e) {
            log("Error discovering forms: " + e.getMessage());
        }
        
        return forms;
    }

    /**
     * Get unique locator string for an element
     */
    private String getLocatorString(Locator locator) {
        // Try to construct a meaningful locator
        String id = locator.getAttribute("id");
        if (id != null && !id.isEmpty()) return "#" + id;
        
        String name = locator.getAttribute("name");
        if (name != null && !name.isEmpty()) return "[name='" + name + "']";
        
        String dataTestId = locator.getAttribute("data-testid");
        if (dataTestId != null && !dataTestId.isEmpty()) return "[data-testid='" + dataTestId + "']";
        
        String role = locator.getAttribute("role");
        if (role != null && !role.isEmpty()) return "[" + role + "]";
        
        String text = locator.textContent();
        if (text != null && !text.trim().isEmpty()) {
            return "text=" + text.trim().substring(0, Math.min(30, text.trim().length()));
        }
        
        return locator.toString();
    }

    // ============ UTILITY METHODS ============

    /**
     * Take screenshot
     */
    public String takeScreenshot(String name) {
        try {
            Path screenshotPath = Path.of("test-output/screenshots/" + name + ".png");
            screenshotPath.getParent().toFile().mkdirs();
            page.screenshot(new Page.ScreenshotOptions().setPath(screenshotPath));
            log("Screenshot saved: " + screenshotPath);
            return screenshotPath.toString();
        } catch (Exception e) {
            log("Failed to take screenshot: " + e.getMessage());
            return null;
        }
    }

    /**
     * Sleep utility
     */
    protected void sleep(long millis) {
        try {
            Thread.sleep(millis);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    /**
     * Log message
     */
    protected void log(String message) {
        System.out.println("[BasePage] " + message);
    }

    /**
     * Wait for page load
     */
    public void waitForLoadState(LoadState state) {
        page.waitForLoadState(state);
    }

    /**
     * Check for console errors
     */
    public List<String> getConsoleErrors() {
        List<String> errors = new ArrayList<>();
        page.onConsole(msg -> {
            if (msg.type() == ConsoleMessage.Type.ERROR) {
                errors.add(msg.text());
            }
        });
        return errors;
    }

    /**
     * Reload page
     */
    public void reload() {
        page.reload();
    }

    /**
     * Go back
     */
    public void goBack() {
        page.goBack();
    }

    /**
     * Go forward
     */
    public void goForward() {
        page.goForward();
    }

    // ============ INNER CLASSES ============

    /**
     * Element information container
     */
    public static class ElementInfo {
        public String tag;
        public String text;
        public String locator;
        public String href;
        public String name;
        public String placeholder;
        public String action;
        public String method;
        public boolean isVisible;
        public int rows;
        public int columns;

        @Override
        public String toString() {
            return String.format("[%s] %s (visible: %s)", tag, text != null ? text : locator, isVisible);
        }
    }
}
