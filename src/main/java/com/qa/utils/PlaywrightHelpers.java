package com.qa.utils;

import com.microsoft.playwright.*;
import com.microsoft.playwright.options.*;
import com.qa.config.TestConfig;

import java.nio.file.*;
import java.time.Duration;
import java.util.*;

/**
 * 🎯 Playwright Helpers - 50+ utility methods for testing.
 */
public class PlaywrightHelpers {
    private Page page;
    private TestConfig config;

    public PlaywrightHelpers(Page page) {
        this.page = page;
        this.config = TestConfig.getInstance();
    }

    // ============ ELEMENT INTERACTIONS ============

    public void click(String selector) {
        page.locator(selector).click();
    }

    public void doubleClick(String selector) {
        page.locator(selector).dblclick();
    }

    public void rightClick(String selector) {
        page.locator(selector).click(new Locator.ClickOptions().setButton(MouseButton.RIGHT));
    }

    public void hover(String selector) {
        page.locator(selector).hover();
    }

    public void fill(String selector, String text) {
        page.locator(selector).fill(text);
    }

    public void type(String selector, String text) {
        page.locator(selector).type(text, new Locator.TypeOptions().setDelay(50));
    }

    public void clear(String selector) {
        page.locator(selector).clear();
    }

    public String textContent(String selector) {
        return page.locator(selector).textContent();
    }

    public String innerText(String selector) {
        return page.locator(selector).innerText();
    }

    public String getAttribute(String selector, String attribute) {
        return page.locator(selector).getAttribute(attribute);
    }

    public boolean isVisible(String selector) {
        return page.locator(selector).isVisible();
    }

    public boolean isEnabled(String selector) {
        return page.locator(selector).isEnabled();
    }

    public boolean isChecked(String selector) {
        return page.locator(selector).isChecked();
    }

    public void check(String selector) {
        page.locator(selector).check();
    }

    public void uncheck(String selector) {
        page.locator(selector).uncheck();
    }

    // ============ NAVIGATION ============

    public void goTo(String url) {
        page.goto(url);
    }

    public void reload() {
        page.reload();
    }

    public void goBack() {
        page.goBack();
    }

    public void goForward() {
        page.goForward();
    }

    public void waitForLoad() {
        page.waitForLoadState(LoadState.LOAD);
    }

    public void waitForNetworkIdle() {
        page.waitForLoadState(LoadState.NETWORKIDLE);
    }

    public void waitForDomContentLoaded() {
        page.waitForLoadState(LoadState.DOMCONTENTLOADED);
    }

    // ============ WAITING ============

    public void waitForSelector(String selector) {
        page.waitForSelector(selector);
    }

    public void waitForSelectorVisible(String selector) {
        page.waitForSelector(selector, new Page.WaitForSelectorOptions().setState(SelectorState.VISIBLE));
    }

    public void waitForSelectorHidden(String selector) {
        page.waitForSelector(selector, new Page.WaitForSelectorOptions().setState(SelectorState.HIDDEN));
    }

    public void waitForTimeout(long milliseconds) {
        try {
            Thread.sleep(milliseconds);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    public Response waitForResponse(String urlPattern) {
        return page.waitForResponse(urlPattern);
    }

    public Request waitForRequest(String urlPattern) {
        return page.waitForRequest(urlPattern);
    }

    public void waitForFunction(String expression) {
        page.evaluate("() => " + expression);
    }

    public void waitForNavigation(Runnable action) {
        page.waitForNavigation(() -> action.run());
    }

    // ============ SCREENSHOTS & MEDIA ============

    public String takeScreenshot(String path) {
        try {
            Path screenshotPath = Paths.get(path);
            screenshotPath.getParent().toFile().mkdirs();
            page.screenshot(new Page.ScreenshotOptions().setPath(screenshotPath));
            return path;
        } catch (Exception e) {
            return null;
        }
    }

    public String takeFullPageScreenshot(String path) {
        try {
            Path screenshotPath = Paths.get(path);
            screenshotPath.getParent().toFile().mkdirs();
            page.screenshot(new Page.ScreenshotOptions().setFullPage(true).setPath(screenshotPath));
            return path;
        } catch (Exception e) {
            return null;
        }
    }

    public byte[] captureScreenshot() {
        return page.screenshot();
    }

    // ============ FRAMES & WINDOWS ============

    public Frame frame(String nameOrId) {
        return page.frame(nameOrId);
    }

    public FrameLocator frameLocator(String selector) {
        return page.frameLocator(selector);
    }

    public Page openInNewTab(String url) {
        return page.context().newPage().then(p -> {
            p.goto(url);
            return p;
        });
    }

    public void closeNewTab(Page newPage) {
        newPage.close();
    }

    public List<String> getAllWindowHandles() {
        return page.context().browser().contexts().stream()
            .flatMap(ctx -> ctx.pages().stream())
            .map(Page::url)
            .toList();
    }

    // ============ EVALUATE & EXECUTE ============

    public Object evaluate(String expression) {
        return page.evaluate(expression);
    }

    public <T> T evaluate(String expression, Object arg) {
        return page.evaluate(expression, arg);
    }

    public Object evaluateOnSelector(String selector, String expression) {
        return page.locator(selector).evaluate(expression);
    }

    public void dispatchEvent(String selector, String eventType) {
        page.locator(selector).dispatchEvent(eventType);
    }

    // ============ KEYBOARD & MOUSE ============

    public void pressKey(String key) {
        page.keyboard().press(key);
    }

    public void typeText(String text) {
        page.keyboard().type(text);
    }

    public void downKey(String key) {
        page.keyboard().down(key);
    }

    public void upKey(String key) {
        page.keyboard().up(key);
    }

    public void mouseClick(double x, double y) {
        page.mouse().click(x, y);
    }

    public void mouseDoubleClick(double x, double y) {
        page.mouse().dblclick(x, y);
    }

    public void mouseMove(double x, double y) {
        page.mouse().move(x, y);
    }

    // ============ SELECTORS & QUERIES ============

    public int count(String selector) {
        return page.locator(selector).count();
    }

    public List<String> allTextContents(String selector) {
        return page.locator(selector).allTextContents();
    }

    public List<String> allInnerTexts(String selector) {
        return page.locator(selector).allInnerTexts();
    }

    public Locator locator(String selector) {
        return page.locator(selector);
    }

    public Locator first(String selector) {
        return page.locator(selector).first();
    }

    public Locator last(String selector) {
        return page.locator(selector).last();
    }

    public Locator nth(int index, String selector) {
        return page.locator(selector).nth(index);
    }

    // ============ FORMS ============

    public void submit(String formSelector) {
        page.locator(formSelector).evaluate("form => form.submit()");
    }

    public void checkRadio(String selector) {
        page.locator(selector).check(new Locator.CheckOptions().setForce(true));
    }

    public void selectOption(String selector, String value) {
        page.locator(selector).selectOption(value);
    }

    public void selectOptionByLabel(String selector, String label) {
        page.locator(selector).selectOption(label);
    }

    public List<String> getSelectedOptions(String selector) {
        return page.locator(selector).evaluateAll(
            "els => els.filter(e => e.selected).map(e => e.value)"
        );
    }

    // ============ NETWORK & API ============

    public Map<String, Request> trackRequests() {
        Map<String, Request> requests = new HashMap<>();
        page.onRequest(request -> requests.put(request.url(), request));
        return requests;
    }

    public Map<String, Response> trackResponses() {
        Map<String, Response> responses = new HashMap<>();
        page.onResponse(response -> responses.put(response.url(), response));
        return responses;
    }

    public List<Request> getFailedRequests() {
        List<Request> failed = new ArrayList<>();
        page.onRequestFailed(request -> failed.add(request));
        return failed;
    }

    public String getRequestPostData(String urlPattern) {
        try {
            Response resp = page.waitForResponse(urlPattern);
            Request req = resp.request();
            return req.postData();
        } catch (Exception e) {
            return null;
        }
    }

    // ============ CONSOLE & LOGGING ============

    public List<String> captureConsoleMessages(ConsoleMessage.Type type) {
        List<String> messages = new ArrayList<>();
        page.onConsole(msg -> {
            if (msg.type() == type) {
                messages.add(msg.text());
            }
        });
        return messages;
    }

    public List<String> getConsoleErrors() {
        return captureConsoleMessages(ConsoleMessage.Type.ERROR);
    }

    public List<String> getConsoleWarnings() {
        return captureConsoleMessages(ConsoleMessage.Type.WARNING);
    }

    // ============ PAGE INFO ============

    public String getUrl() {
        return page.url();
    }

    public String getTitle() {
        return page.title();
    }

    public ViewportSize getViewportSize() {
        return page.viewportSize();
    }

    public void setViewportSize(int width, int height) {
        page.setViewportSize(width, height);
    }

    public boolean isMobile() {
        return page.viewportSize().width < 768;
    }

    public boolean isTablet() {
        int width = page.viewportSize().width;
        return width >= 768 && width < 1024;
    }

    public boolean isDesktop() {
        return page.viewportSize().width >= 1024;
    }

    // ============ ACCESSIBILITY ============

    public AccessibilitySnapshot getAccessibilitySnapshot() {
        return page.accessibility().snapshot();
    }

    public boolean hasAriaLabels() {
        return (int) page.evaluate(
            "() => document.querySelectorAll('[aria-label]').length"
        ) > 0;
    }

    public boolean hasProperHeadingStructure() {
        return (boolean) page.evaluate(
            "() => { const hs = document.querySelectorAll('h1,h2,h3,h4,h5,h6'); " +
            "let prev = 0; for (const h of hs) { const level = parseInt(h.tagName[1]); " +
            "if (level - prev > 1) return false; prev = level; } return true; }"
        );
    }

    // ============ COOKIES ============

    public List<Cookie> getCookies() {
        return page.context().cookies();
    }

    public Cookie getCookie(String name) {
        return page.context().cookies().stream()
            .filter(c -> c.name.equals(name))
            .findFirst().orElse(null);
    }

    public void setCookie(String name, String value) {
        page.context().addCookies(List.of(
            new Cookie(name, value)
        ));
    }

    public void deleteCookie(String name) {
        page.context().deleteCookies(name);
    }

    public void clearCookies() {
        page.context().clearCookies();
    }

    // ============ STORAGE ============

    public Object getLocalStorage(String key) {
        return page.evaluate("localStorage.getItem(arguments[0])", key);
    }

    public void setLocalStorage(String key, String value) {
        page.evaluate("localStorage.setItem(arguments[0], arguments[1])", key, value);
    }

    public void clearLocalStorage() {
        page.evaluate("localStorage.clear()");
    }

    public Object getSessionStorage(String key) {
        return page.evaluate("sessionStorage.getItem(arguments[0])", key);
    }

    public void setSessionStorage(String key, String value) {
        page.evaluate("sessionStorage.setItem(arguments[0], arguments[1])", key, value);
    }

    public void clearSessionStorage() {
        page.evaluate("sessionStorage.clear()");
    }

    // ============ VIDEO RECORDING ============

    public Path startVideoRecording(String path) {
        try {
            Path videoPath = Paths.get(path);
            videoPath.getParent().toFile().mkdirs();
            Video video = page.video();
            return video.path();
        } catch (Exception e) {
            return null;
        }
    }

    // ============ PERFORMANCE ============

    public double measurePageLoadTime() {
        long start = System.currentTimeMillis();
        page.reload();
        return System.currentTimeMillis() - start;
    }

    public Map<String, Double> getPerformanceMetrics() {
        return page.evaluate("() => { const timing = performance.timing; return { " +
            "pageLoad: timing.loadEventEnd - timing.navigationStart, " +
            "domReady: timing.domContentLoadedEventEnd - timing.navigationStart, " +
            "networkLatency: timing.responseEnd - timing.requestStart }; }"
        );
    }

    // ============ FILE UPLOAD ============

    public void uploadFile(String selector, String filePath) {
        page.locator(selector).setInputFiles(Paths.get(filePath));
    }

    public void uploadMultipleFiles(String selector, String... filePaths) {
        page.locator(selector).setInputFiles(
            Arrays.stream(filePaths).map(Paths::get).toList()
        );
    }

    public void removeUploadedFiles(String selector) {
        page.locator(selector).setInputFiles();
    }
}
