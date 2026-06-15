package com.qa.pages;

import com.microsoft.playwright.*;
import com.microsoft.playwright.options.*;

import java.util.List;
import java.util.Map;

/**
 * DashboardPage - Page Object for dashboard and navigation testing.
 * Implements comprehensive UI element discovery.
 */
public class DashboardPage extends BasePage {

    // Navigation elements
    private static final String SIDEBAR = "#sidebar, .sidebar, nav, [role='navigation']";
    private static final String MENU_ITEMS = "nav a, .menu-item, .nav-link, [role='menuitem']";
    private static final String BREADCRUMB = ".breadcrumb, [aria-label='breadcrumb']";
    private static final String LOGOUT_BUTTON = "#logout, button:has-text('Logout'), a:has-text('Logout'), [href*='logout']";

    // Dashboard widgets
    private static final String WIDGETS = ".widget, .card, .dashboard-widget, [role='region']";
    private static final String STATISTICS = ".statistic, .metric, .counter, .stats";
    private static final String TABLES = "table, .data-table, .table-responsive";
    private static final String CHARTS = ".chart, .graph, canvas";

    // Content elements
    private static final String HEADING = "h1, h2, h3, h4, h5, h6";
    private static final String PARAGRAPHS = "p";
    private static final String IMAGES = "img";
    private static final String VIDEOS = "video";

    // Modal and dialogs
    private static final String MODALS = "[role='dialog'], .modal, .dialog";
    private static final String TOASTS = ".toast, .notification, .alert";

    // User menu
    private static final String USER_MENU = ".user-menu, .profile-menu, [aria-label='User menu']";
    private static final String USER_NAME = ".user-name, .username, .profile-name";

    public DashboardPage(Page page) {
        super(page);
    }

    // ============ NAVIGATION METHODS ============

    /**
     * Click on a menu item by text
     */
    public void clickMenuItem(String menuText) {
        String locator = String.format("nav a:has-text('%s'), .menu-item:has-text('%s'), [role='menuitem']:has-text('%s')", 
            menuText, menuText, menuText);
        clickWithRetry(locator.split(", "));
    }

    /**
     * Navigate to menu item
     */
    public boolean navigateTo(String menuPath) {
        String[] parts = menuPath.split(" > ");
        for (String part : parts) {
            clickMenuItem(part.trim());
            sleep(300);
        }
        return true;
    }

    /**
     * Get all menu items
     */
    public List<String> getMenuItems() {
        try {
            return page.locator(MENU_ITEMS).allTextContents();
        } catch (Exception e) {
            return List.of();
        }
    }

    /**
     * Check if breadcrumb is displayed
     */
    public String getBreadcrumb() {
        try {
            return page.locator(BREADCRUMB).textContent();
        } catch (Exception e) {
            return "";
        }
    }

    /**
     * Click logout
     */
    public void logout() {
        try {
            // First click user menu if exists
            if (elementExists(USER_MENU)) {
                clickWithRetry(USER_MENU.split(", "));
                sleep(200);
            }
            clickWithRetry(LOGOUT_BUTTON.split(", "));
            log("Logged out successfully");
        } catch (Exception e) {
            log("Logout failed: " + e.getMessage());
        }
    }

    // ============ DASHBOARD WIDGET METHODS ============

    /**
     * Get all dashboard widgets
     */
    public List<ElementInfo> getWidgets() {
        List<ElementInfo> widgets = new java.util.ArrayList<>();
        try {
            for (Locator widget : page.locator(WIDGETS).all()) {
                ElementInfo info = new ElementInfo();
                info.tag = "widget";
                info.text = widget.textContent();
                info.locator = widget.locator("//..").textContent();
                widgets.add(info);
            }
        } catch (Exception e) {
            log("Error getting widgets: " + e.getMessage());
        }
        return widgets;
    }

    /**
     * Get statistics values
     */
    public Map<String, String> getStatistics() {
        Map<String, String> stats = new java.util.HashMap<>();
        try {
            for (Locator stat : page.locator(STATISTICS).all()) {
                String label = stat.locator(".label, .title").textContent();
                String value = stat.locator(".value, .number").textContent();
                stats.put(label, value);
            }
        } catch (Exception e) {
            log("Error getting statistics: " + e.getMessage());
        }
        return stats;
    }

    /**
     * Get table data
     */
    public List<List<String>> getTableData(String tableLocator) {
        List<List<String>> data = new java.util.ArrayList<>();
        try {
            Locator table = page.locator(tableLocator);
            for (Locator row : table.locator("tr").all()) {
                List<String> rowData = new java.util.ArrayList<>();
                for (Locator cell : row.locator("td, th").all()) {
                    rowData.add(cell.textContent());
                }
                data.add(rowData);
            }
        } catch (Exception e) {
            log("Error getting table data: " + e.getMessage());
        }
        return data;
    }

    // ============ USER MENU METHODS ============

    /**
     * Get user name from dashboard
     */
    public String getUserName() {
        try {
            return getText(USER_NAME.split(", "));
        } catch (Exception e) {
            return "";
        }
    }

    /**
     * Check if user is logged in
     */
    public boolean isLoggedIn() {
        return elementExists(USER_MENU) || elementExists(USER_NAME);
    }

    // ============ MODAL METHODS ============

    /**
     * Check if modal is open
     */
    public boolean isModalOpen() {
        return elementExists(MODALS);
    }

    /**
     * Close modal if open
     */
    public void closeModal() {
        try {
            if (isModalOpen()) {
                page.keyboard().press("Escape");
                sleep(300);
            }
        } catch (Exception e) {
            log("Error closing modal: " + e.getMessage());
        }
    }

    /**
     * Get all open toasts/notifications
     */
    public List<String> getToasts() {
        List<String> toasts = new java.util.ArrayList<>();
        try {
            for (Locator toast : page.locator(TOASTS).all()) {
                if (toast.isVisible()) {
                    toasts.add(toast.textContent());
                }
            }
        } catch (Exception e) {
            // Ignore
        }
        return toasts;
    }

    // ============ CONTENT METHODS ============

    /**
     * Get page heading
     */
    public String getPageHeading() {
        try {
            return page.locator(HEADING).first().textContent();
        } catch (Exception e) {
            return "";
        }
    }

    /**
     * Get all headings
     */
    public List<String> getAllHeadings() {
        List<String> headings = new java.util.ArrayList<>();
        try {
            for (Locator h : page.locator(HEADING).all()) {
                headings.add(h.textContent());
            }
        } catch (Exception e) {
            // Ignore
        }
        return headings;
    }

    /**
     * Check if page has images
     */
    public int getImageCount() {
        try {
            return page.locator(IMAGES).count();
        } catch (Exception e) {
            return 0;
        }
    }

    /**
     * Check if images have alt text (accessibility)
     */
    public boolean hasImagesWithAltText() {
        try {
            int total = page.locator(IMAGES).count();
            int withAlt = page.locator(IMAGES + "[alt]").count();
            return total == withAlt;
        } catch (Exception e) {
            return false;
        }
    }

    // ============ FORM METHODS ============

    /**
     * Check if forms are accessible
     */
    public boolean areFormsAccessible() {
        try {
            // Check if all form inputs have labels
            int inputsWithoutLabels = page.locator("input:not([aria-label]):not([id])").count();
            return inputsWithoutLabels == 0;
        } catch (Exception e) {
            return false;
        }
    }

    // ============ AI DISCOVERY METHODS ============

    /**
     * Get comprehensive page analysis
     */
    public PageAnalysis analyzePage() {
        PageAnalysis analysis = new PageAnalysis();
        
        // Elements discovery
        Map<String, List<ElementInfo>> elements = discoverInteractiveElements();
        analysis.buttons = elements.get("buttons");
        analysis.links = elements.get("links");
        analysis.inputs = elements.get("inputs");
        analysis.dropdowns = elements.get("dropdowns");
        analysis.tables = elements.get("tables");
        analysis.forms = elements.get("forms");

        // Dashboard specific
        analysis.widgets = getWidgets();
        analysis.menuItems = getMenuItems();
        analysis.headings = getAllHeadings();
        analysis.toasts = getToasts();
        
        // Page info
        analysis.url = getCurrentUrl();
        analysis.title = getTitle();
        analysis.heading = getPageHeading();
        
        // Statistics
        analysis.statistics = getStatistics();
        
        // Accessibility
        analysis.hasProperLabels = areFormsAccessible();
        analysis.imagesHaveAlt = hasImagesWithAltText();

        return analysis;
    }

    /**
     * Build navigation tree from sidebar
     */
    public NavigationTree buildNavigationTree() {
        NavigationTree tree = new NavigationTree();
        tree.root = getPageHeading();
        tree.menuItems = getMenuItems();
        tree.breadcrumb = getBreadcrumb();
        return tree;
    }

    // ============ INNER CLASSES ============

    /**
     * Page analysis result
     */
    public static class PageAnalysis {
        public String url;
        public String title;
        public String heading;
        public List<ElementInfo> buttons;
        public List<ElementInfo> links;
        public List<ElementInfo> inputs;
        public List<ElementInfo> dropdowns;
        public List<ElementInfo> tables;
        public List<ElementInfo> forms;
        public List<ElementInfo> widgets;
        public List<String> menuItems;
        public List<String> headings;
        public List<String> toasts;
        public Map<String, String> statistics;
        public boolean hasProperLabels;
        public boolean imagesHaveAlt;

        public String summary() {
            int totalElements = (buttons != null ? buttons.size() : 0) +
                (links != null ? links.size() : 0) +
                (inputs != null ? inputs.size() : 0) +
                (dropdowns != null ? dropdowns.size() : 0);
            
            return String.format(
                "Page Analysis: %d buttons, %d links, %d inputs, %d dropdowns, %d forms, %d tables",
                buttons != null ? buttons.size() : 0,
                links != null ? links.size() : 0,
                inputs != null ? inputs.size() : 0,
                dropdowns != null ? dropdowns.size() : 0,
                forms != null ? forms.size() : 0,
                tables != null ? tables.size() : 0
            );
        }
    }

    /**
     * Navigation tree structure
     */
    public static class NavigationTree {
        public String root;
        public List<String> menuItems;
        public String breadcrumb;
    }
}
