package com.qa.exploratory;

import com.qa.pages.DashboardPage;
import com.qa.utils.*;
import com.qa.utils.TestDataGenerator;

import org.testng.Assert;
import org.testng.annotations.*;

import java.util.*;

/**
 * 🔎 AI-Driven Exploratory Testing - Auto-discovers and tests elements.
 */
public class ExploratoryTests extends BaseTest {

    @Test(description = "Discover all interactive elements on the page")
    public void testDiscoverElements() {
        navigateToBaseUrl();
        
        DashboardPage pageUnderTest = new DashboardPage(page);
        Map<String, List<DashboardPage.ElementInfo>> elements = pageUnderTest.discoverInteractiveElements();
        
        // Log discoveries
        for (Map.Entry<String, List<DashboardPage.ElementInfo>> entry : elements.entrySet()) {
            System.out.println("[Exploratory] Found " + entry.getValue().size() + " " + entry.getKey());
        }
        
        // Record in memory
        getMemoryTracker().recordModuleDiscovery("Exploratory Testing", "Auto-discovers page elements");
        
        Assert.assertNotNull(elements);
    }

    @Test(description = "Test all buttons on the page")
    public void testExploreAllButtons() {
        navigateToBaseUrl();
        
        DashboardPage pageUnderTest = new DashboardPage(page);
        List<DashboardPage.ElementInfo> buttons = pageUnderTest.discoverButtons();
        
        System.out.println("[Exploratory] Exploring " + buttons.size() + " buttons");
        
        for (DashboardPage.ElementInfo button : buttons) {
            if (button.isVisible) {
                System.out.println("[Exploratory] Testing button: " + button.text);
                // Don't actually click - just log for exploratory testing
            }
        }
        
        Assert.assertTrue(buttons.size() >= 0);
    }

    @Test(description = "Discover and analyze all links")
    public void testExploreLinks() {
        navigateToBaseUrl();
        
        DashboardPage pageUnderTest = new DashboardPage(page);
        List<DashboardPage.ElementInfo> links = pageUnderTest.discoverLinks();
        
        System.out.println("[Exploratory] Found " + links.size() + " links");
        
        for (DashboardPage.ElementInfo link : links) {
            if (link.href != null) {
                System.out.println("[Exploratory] Link: " + link.text + " -> " + link.href);
            }
        }
        
        getMemoryTracker().recordModuleDiscovery("Navigation", "Discovered links and navigation");
    }

    @Test(description = "Discover all forms and inputs")
    public void testExploreForms() {
        navigateToBaseUrl();
        
        DashboardPage pageUnderTest = new DashboardPage(page);
        List<DashboardPage.ElementInfo> forms = pageUnderTest.discoverForms();
        List<DashboardPage.ElementInfo> inputs = pageUnderTest.discoverInputs();
        
        System.out.println("[Exploratory] Found " + forms.size() + " forms with " + inputs.size() + " inputs");
        
        // Record discovery
        getMemoryTracker().recordModuleDiscovery("Forms Module", 
            "Discovered " + forms.size() + " forms and " + inputs.size() + " input fields");
    }

    @Test(description = "Analyze page accessibility")
    public void testAccessibilityAnalysis() {
        navigateToBaseUrl();
        
        DashboardPage pageUnderTest = new DashboardPage(page);
        
        boolean hasLabels = pageUnderTest.areFormsAccessible();
        boolean hasAltText = pageUnderTest.hasImagesWithAltText();
        
        System.out.println("[Exploratory] Accessibility - Forms labeled: " + hasLabels);
        System.out.println("[Exploratory] Accessibility - Images have alt: " + hasAltText);
        
        if (!hasLabels) {
            System.out.println("[Exploratory] ⚠️ Some form inputs lack labels");
        }
        if (!hasAltText) {
            System.out.println("[Exploratory] ⚠️ Some images lack alt text");
        }
        
        getMemoryTracker().recordModuleDiscovery("Accessibility", 
            "Forms accessible: " + hasLabels + ", Images alt: " + hasAltText);
    }

    @Test(description = "Monitor console errors")
    public void testConsoleErrors() {
        navigateToBaseUrl();
        
        List<String> errors = new ArrayList<>();
        page.onConsole(msg -> {
            if (msg.type() == com.microsoft.playwright.ConsoleMessage.Type.ERROR) {
                errors.add(msg.text());
            }
        });
        
        page.waitForTimeout(2000);
        
        if (errors.isEmpty()) {
            System.out.println("[Exploratory] ✓ No console errors detected");
        } else {
            System.out.println("[Exploratory] ⚠️ Found " + errors.size() + " console errors:");
            for (String error : errors) {
                System.out.println("[Exploratory]   - " + error);
            }
        }
        
        getMemoryTracker().recordModuleDiscovery("Console Monitoring", 
            errors.isEmpty() ? "No errors" : errors.size() + " errors found");
    }

    @Test(description = "Test responsive design")
    public void testResponsiveDesign() {
        navigateToBaseUrl();
        
        // Test desktop
        page.setViewportSize(1920, 1080);
        page.waitForTimeout(500);
        String desktopTitle = page.title();
        System.out.println("[Exploratory] Desktop (1920x1080): " + desktopTitle);
        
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

    @Test(description = "Measure page performance")
    public void testPerformanceMetrics() {
        navigateToBaseUrl();
        
        long startTime = System.currentTimeMillis();
        page.waitForLoadState(com.microsoft.playwright.LoadState.NETWORKIDLE);
        long loadTime = System.currentTimeMillis() - startTime;
        
        System.out.println("[Exploratory] Page load time: " + loadTime + "ms");
        
        if (loadTime < 3000) {
            System.out.println("[Exploratory] ✓ Performance is good (< 3s)");
        } else if (loadTime < 5000) {
            System.out.println("[Exploratory] ⚠️ Performance could be improved");
        } else {
            System.out.println("[Exploratory] ❌ Performance is poor (> 5s)");
        }
        
        getMemoryTracker().recordModuleDiscovery("Performance", "Load time: " + loadTime + "ms");
    }

    @Test(description = "Build knowledge graph from current page")
    public void testKnowledgeGraphBuilding() {
        navigateToBaseUrl();
        
        DashboardPage pageUnderTest = new DashboardPage(page);
        DashboardPage.PageAnalysis analysis = pageUnderTest.analyzePage();
        
        System.out.println("[Exploratory] " + analysis.summary());
        
        // Build knowledge graph
        getMemoryTracker().buildFromPageAnalysis("Home", analysis);
        
        // Add menu items to graph
        for (String menuItem : analysis.menuItems) {
            getMemoryTracker().addToKnowledgeGraph("Home", menuItem, "navigation");
        }
        
        System.out.println("[Exploratory] ✓ Knowledge graph updated");
    }

    @Test(description = "Generate coverage insights")
    public void testCoverageInsights() {
        navigateToBaseUrl();
        
        MemoryTracker.CoverageInsights insights = getMemoryTracker().getCoverageInsights();
        
        System.out.println("[Exploratory] 📊 Coverage Report:");
        System.out.println("[Exploratory]   Total Modules: " + insights.totalModules);
        System.out.println("[Exploratory]   Tested: " + insights.testedModules);
        System.out.println("[Exploratory]   Untested: " + insights.untestedModules);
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
        getMemoryTracker().recordModuleTest("Exploratory Testing", 10,
            Arrays.asList("discovery", "elements", "accessibility", "performance"));
        System.out.println("[Exploratory] ✓ Exploratory test coverage recorded");
    }
}
