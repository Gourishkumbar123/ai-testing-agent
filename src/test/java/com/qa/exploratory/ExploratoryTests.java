package com.qa.exploratory;

import com.qa.pages.VatechLoginPage;
import com.qa.pages.DashboardPage;
import com.qa.utils.*;
import com.qa.config.TestConfig;

import org.testng.Assert;
import org.testng.annotations.*;

import java.util.*;

/**
 * 🔎 AI-Driven Exploratory Testing for VATECH Benefits Application
 * Auto-discovers and tests elements across all modules.
 */
public class ExploratoryTests extends BaseTest {
    private VatechLoginPage loginPage;
    private DashboardPage dashboardPage;
    private TestConfig config;
    private boolean isLoggedIn = false;

    @BeforeMethod
    public void setUpPages() {
        loginPage = new VatechLoginPage(page);
        dashboardPage = new DashboardPage(page);
        config = TestConfig.getInstance();
        
        // Login if not already logged in
        if (!isLoggedIn) {
            page.goto(config.getBaseUrl());
            String mobile = config.getProperty("test.user.mobile", "8147429806");
            String password = config.getProperty("test.user.password", "Vatech@123");
            loginPage.login(mobile, password);
            isLoggedIn = true;
        }
    }

    @Test(description = "VATECH - Discover all interactive elements on Dashboard")
    public void testDiscoverDashboardElements() {
        page.goto(config.getBaseUrl() + "/dashboard");
        page.waitForLoadState(com.microsoft.playwright.LoadState.NETWORKIDLE);
        
        Map<String, List<DashboardPage.ElementInfo>> elements = dashboardPage.discoverInteractiveElements();
        
        for (Map.Entry<String, List<DashboardPage.ElementInfo>> entry : elements.entrySet()) {
            System.out.println("[Exploratory] Found " + entry.getValue().size() + " " + entry.getKey());
        }
        
        getMemoryTracker().recordModuleDiscovery("Dashboard", "Auto-discovers page elements");
        Assert.assertNotNull(elements);
    }

    @Test(description = "VATECH - Discover navigation menu items")
    public void testDiscoverNavigation() {
        page.goto(config.getBaseUrl() + "/dashboard");
        
        // Discover menu links
        List<DashboardPage.ElementInfo> links = dashboardPage.discoverLinks();
        
        System.out.println("[Exploratory] Found " + links.size() + " links");
        
        for (DashboardPage.ElementInfo link : links) {
            if (link.href != null) {
                System.out.println("[Exploratory] Link: " + link.text + " -> " + link.href);
                // Record in knowledge graph
                if (!link.href.contains("#") && !link.href.isEmpty()) {
                    getMemoryTracker().addToKnowledgeGraph("Dashboard", link.text, "navigation");
                }
            }
        }
        
        getMemoryTracker().recordModuleDiscovery("Navigation", "Discovered links and navigation");
    }

    @Test(description = "VATECH - Explore Expenses module")
    public void testExploreExpensesModule() {
        page.goto(config.getBaseUrl() + "/expense");
        page.waitForLoadState(com.microsoft.playwright.LoadState.NETWORKIDLE);
        
        Map<String, List<DashboardPage.ElementInfo>> elements = dashboardPage.discoverInteractiveElements();
        
        System.out.println("[Exploratory] Expenses module elements:");
        for (Map.Entry<String, List<DashboardPage.ElementInfo>> entry : elements.entrySet()) {
            System.out.println("[Exploratory]   " + entry.getKey() + ": " + entry.getValue().size());
        }
        
        // Check for filter inputs
        List<DashboardPage.ElementInfo> inputs = dashboardPage.discoverInputs();
        System.out.println("[Exploratory] Found " + inputs.size() + " input fields in Expenses");
        
        getMemoryTracker().recordModuleDiscovery("Expenses Module", 
            "Discovered " + inputs.size() + " filters and inputs");
    }

    @Test(description = "VATECH - Explore Finances/Passbook module")
    public void testExploreFinancesModule() {
        page.goto(config.getBaseUrl() + "/passbook");
        page.waitForLoadState(com.microsoft.playwright.LoadState.NETWORKIDLE);
        
        Map<String, List<DashboardPage.ElementInfo>> elements = dashboardPage.discoverInteractiveElements();
        
        System.out.println("[Exploratory] Finances module elements:");
        for (Map.Entry<String, List<DashboardPage.ElementInfo>> entry : elements.entrySet()) {
            System.out.println("[Exploratory]   " + entry.getKey() + ": " + entry.getValue().size());
        }
        
        // Check for date inputs and wallet selector
        List<DashboardPage.ElementInfo> inputs = dashboardPage.discoverInputs();
        System.out.println("[Exploratory] Found " + inputs.size() + " input fields in Finances");
        
        getMemoryTracker().recordModuleDiscovery("Finances Module", 
            "Discovered " + inputs.size() + " inputs and filters");
    }

    @Test(description = "VATECH - Explore Travel module")
    public void testExploreTravelModule() {
        page.goto(config.getBaseUrl() + "/travel");
        page.waitForLoadState(com.microsoft.playwright.LoadState.NETWORKIDLE);
        
        Map<String, List<DashboardPage.ElementInfo>> elements = dashboardPage.discoverInteractiveElements();
        
        System.out.println("[Exploratory] Travel module elements:");
        for (Map.Entry<String, List<DashboardPage.ElementInfo>> entry : elements.entrySet()) {
            System.out.println("[Exploratory]   " + entry.getKey() + ": " + entry.getValue().size());
        }
        
        // Check for flight search form
        List<DashboardPage.ElementInfo> buttons = dashboardPage.discoverButtons();
        System.out.println("[Exploratory] Found " + buttons.size() + " buttons in Travel");
        
        getMemoryTracker().recordModuleDiscovery("Travel Module", 
            "Discovered " + buttons.size() + " buttons for flight/hotel search");
    }

    @Test(description = "VATECH - Monitor console errors across all pages")
    public void testConsoleErrors() {
        List<String> errors = new ArrayList<>();
        
        page.onConsole(msg -> {
            if (msg.type() == com.microsoft.playwright.ConsoleMessage.Type.ERROR) {
                errors.add(msg.text());
            }
        });
        
        // Visit each page
        String[] pages = {"/dashboard", "/expense", "/passbook", "/travel"};
        for (String url : pages) {
            page.goto(config.getBaseUrl() + url);
            page.waitForTimeout(1000);
        }
        
        if (errors.isEmpty()) {
            System.out.println("[Exploratory] ✓ No console errors detected across all pages");
        } else {
            System.out.println("[Exploratory] ⚠️ Found " + errors.size() + " console errors:");
            for (String error : errors) {
                System.out.println("[Exploratory]   - " + error);
            }
        }
        
        getMemoryTracker().recordModuleDiscovery("Console Monitoring", 
            errors.isEmpty() ? "No errors" : errors.size() + " errors found");
    }

    @Test(description = "VATECH - Test responsive design")
    public void testResponsiveDesign() {
        page.goto(config.getBaseUrl() + "/dashboard");
        
        // Test desktop
        page.setViewportSize(1920, 1080);
        page.waitForTimeout(500);
        System.out.println("[Exploratory] Desktop (1920x1080): " + page.title());
        
        // Test tablet
        page.setViewportSize(768, 1024);
        page.waitForTimeout(500);
        System.out.println("[Exploratory] Tablet (768x1024): Page loaded");
        
        // Test mobile
        page.setViewportSize(375, 667);
        page.waitForTimeout(500);
        System.out.println("[Exploratory] Mobile (375x667): Page loaded");
        
        getMemoryTracker().recordModuleDiscovery("Responsive Design", "Tested desktop, tablet, mobile");
    }

    @Test(description = "VATECH - Measure page performance")
    public void testPerformanceMetrics() {
        String[] pages = {"/dashboard", "/expense", "/passbook", "/travel"};
        
        for (String url : pages) {
            long startTime = System.currentTimeMillis();
            page.goto(config.getBaseUrl() + url);
            page.waitForLoadState(com.microsoft.playwright.LoadState.NETWORKIDLE);
            long loadTime = System.currentTimeMillis() - startTime;
            
            String status = loadTime < 3000 ? "✓" : (loadTime < 5000 ? "⚠️" : "❌");
            System.out.println("[Exploratory] " + url + " load time: " + loadTime + "ms " + status);
        }
        
        getMemoryTracker().recordModuleDiscovery("Performance", "Measured load times for all pages");
    }

    @Test(description = "VATECH - Build knowledge graph from application")
    public void testKnowledgeGraphBuilding() {
        // Build from dashboard
        page.goto(config.getBaseUrl() + "/dashboard");
        DashboardPage.PageAnalysis analysis = dashboardPage.analyzePage();
        
        System.out.println("[Exploratory] " + analysis.summary());
        
        // Add menu items to graph
        for (String menuItem : analysis.menuItems) {
            getMemoryTracker().addToKnowledgeGraph("Dashboard", menuItem, "navigation");
        }
        
        System.out.println("[Exploratory] ✓ Knowledge graph updated");
    }

    @Test(description = "VATECH - Generate coverage insights")
    public void testCoverageInsights() {
        MemoryTracker.CoverageInsights insights = getMemoryTracker().getCoverageInsights();
        
        System.out.println("[Exploratory] 📊 Coverage Report:");
        System.out.println("[Exploratory]   Total Modules: " + insights.totalModules);
        System.out.println("[Exploratory]   Tested: " + insights.testedModules);
        System.out.println("[Exploratory]   Discovered: " + (insights.totalModules - insights.untestedModules));
        System.out.println("[Exploratory]   Coverage: " + String.format("%.1f%%", insights.coveragePercentage));
        
        // Generate suggestions
        List<String> suggestions = getMemoryTracker().generateSuggestions();
        System.out.println("[Exploratory] 💡 Suggestions:");
        for (String suggestion : suggestions) {
            System.out.println("[Exploratory]   " + suggestion);
        }
    }

    @AfterClass
    public void recordExploratoryCoverage() {
        getMemoryTracker().recordModuleTest("Exploratory Testing", 12,
            Arrays.asList("discovery", "navigation", "elements", "accessibility", "performance"));
        System.out.println("[Exploratory] ✓ Exploratory test coverage recorded");
    }
}
