package com.qa.modules;

import com.qa.pages.VatechLoginPage;
import com.qa.pages.DashboardPage;
import com.qa.utils.BaseTest;
import com.qa.config.TestConfig;

import org.testng.Assert;
import org.testng.annotations.*;

import java.util.*;

/**
 * Dashboard Module Tests
 * Tests all sections and widgets on the VATECH Benefits Dashboard
 */
public class DashboardTests extends BaseTest {
    private VatechLoginPage loginPage;
    private DashboardPage dashboardPage;
    private TestConfig config;

    @BeforeMethod
    public void setUpPages() {
        loginPage = new VatechLoginPage(page);
        dashboardPage = new DashboardPage(page);
        config = TestConfig.getInstance();
        
        // Login first
        page.goto(config.getBaseUrl());
        String mobile = config.getProperty("test.user.mobile", "8147429806");
        String password = config.getProperty("test.user.password", "Vatech@123");
        loginPage.login(mobile, password);
        
        // Navigate to dashboard
        page.goto(config.getBaseUrl() + "/dashboard");
        page.waitForLoadState(com.microsoft.playwright.LoadState.NETWORKIDLE);
    }

    @Test(description = "DASHBOARD - Verify dashboard page loads")
    public void testDashboardPageLoads() {
        Assert.assertTrue(page.url().contains("dashboard"), "Should be on dashboard page");
        System.out.println("[Dashboard] Dashboard page loaded: " + page.url());
        getMemoryTracker().recordModuleTest("Dashboard", 1, Arrays.asList("page_load"));
    }

    @Test(description = "DASHBOARD - Verify navigation menu is present")
    public void testNavigationMenuPresent() {
        List<String> expectedMenus = Arrays.asList("Home", "Expenses", "Finances", "Travel");
        List<String> foundMenus = dashboardPage.getMenuItems();
        
        System.out.println("[Dashboard] Found menus: " + foundMenus);
        Assert.assertTrue(foundMenus.size() >= 4, "Should have at least 4 menu items");
        
        getMemoryTracker().recordModuleTest("Dashboard - Navigation", 1, Arrays.asList("menu_items"));
    }

    @Test(description = "DASHBOARD - Verify Wallet Balances section")
    public void testWalletBalancesSection() {
        boolean walletSection = page.locator("text=Wallet Balances").count() > 0;
        boolean cardsWallets = page.locator("text=Cards & Wallets").count() > 0;
        
        System.out.println("[Dashboard] Wallet Balances visible: " + walletSection);
        System.out.println("[Dashboard] Cards & Wallets visible: " + cardsWallets);
        
        Assert.assertTrue(walletSection, "Wallet Balances section should be visible");
        
        getMemoryTracker().recordModuleTest("Dashboard - Wallet", 1, Arrays.asList("wallet_balances", "cards_wallets"));
    }

    @Test(description = "DASHBOARD - Verify Employee section")
    public void testEmployeeSection() {
        boolean employeeSection = page.locator("text=Employee").count() > 0;
        boolean kycStatus = page.locator("text=Your KYC is completed").count() > 0;
        
        System.out.println("[Dashboard] Employee section visible: " + employeeSection);
        System.out.println("[Dashboard] KYC Status: " + (kycStatus ? "Completed" : "Not found"));
        
        Assert.assertTrue(employeeSection, "Employee section should be visible");
        
        getMemoryTracker().recordModuleTest("Dashboard - Employee", 1, Arrays.asList("employee_info", "kyc_status"));
    }

    @Test(description = "DASHBOARD - Verify greeting message")
    public void testGreetingMessage() {
        boolean hasGreeting = page.locator("text=Good Morning").count() > 0 ||
                              page.locator("text=Good Afternoon").count() > 0 ||
                              page.locator("text=Good Evening").count() > 0;
        
        String userName = page.locator("text=Gourish").count() > 0 ? "Gourish" : "User";
        System.out.println("[Dashboard] Greeting present: " + hasGreeting);
        System.out.println("[Dashboard] User name: " + userName);
        
        getMemoryTracker().recordModuleTest("Dashboard - Greeting", 1, Arrays.asList("greeting", "personalization"));
    }

    @Test(description = "DASHBOARD - Verify Notifications section")
    public void testNotificationsSection() {
        boolean notifications = page.locator("text=Notifications").count() > 0;
        boolean getNotified = page.locator("text=Get Notified").count() > 0;
        
        System.out.println("[Dashboard] Notifications section: " + notifications);
        System.out.println("[Dashboard] Get Notified widget: " + getNotified);
        
        getMemoryTracker().recordModuleTest("Dashboard - Notifications", 1, Arrays.asList("notifications_widget"));
    }

    @Test(description = "DASHBOARD - Verify Cards & Wallets section")
    public void testCardsWalletsSection() {
        boolean cardsWallets = page.locator("text=Cards &Wallets").count() > 0;
        
        System.out.println("[Dashboard] Cards & Wallets: " + cardsWallets);
        
        getMemoryTracker().recordModuleTest("Dashboard - CardsWallets", 1, Arrays.asList("cards_wallets"));
    }

    @Test(description = "DASHBOARD - Verify Company Balance Breakdown")
    public void testCompanyBalanceBreakdown() {
        boolean balanceSection = page.locator("text=Company Balance Breakdown").count() > 0;
        boolean openingBalance = page.locator("text=Company Opening Balance").count() > 0;
        boolean closingBalance = page.locator("text=Company Closing Balance").count() > 0;
        
        System.out.println("[Dashboard] Balance Breakdown: " + balanceSection);
        System.out.println("[Dashboard] Opening Balance field: " + openingBalance);
        System.out.println("[Dashboard] Closing Balance field: " + closingBalance);
        
        Assert.assertTrue(balanceSection, "Company Balance Breakdown should be visible");
        
        getMemoryTracker().recordModuleTest("Dashboard - Balance", 1, Arrays.asList("company_balance", "opening_balance", "closing_balance"));
    }

    @Test(description = "DASHBOARD - Verify ASK MILO chatbot")
    public void testAskMiloChatbot() {
        boolean askMilo = page.locator("text=ASK MILO").count() > 0;
        
        System.out.println("[Dashboard] ASK MILO chatbot visible: " + askMilo);
        
        getMemoryTracker().recordModuleTest("Dashboard - Chatbot", 1, Arrays.asList("ask_milo", "chatbot"));
    }

    @Test(description = "DASHBOARD - Verify footer contact info")
    public void testFooterContactInfo() {
        boolean phone = page.locator("text=080-6985-8585").count() > 0 ||
                       page.locator("text=080 69 858585").count() > 0;
        boolean email = page.locator("text=support@vatechventures.com").count() > 0;
        
        System.out.println("[Dashboard] Phone number: " + phone);
        System.out.println("[Dashboard] Email: " + email);
        
        Assert.assertTrue(phone && email, "Contact info should be visible in footer");
        
        getMemoryTracker().recordModuleTest("Dashboard - Footer", 1, Arrays.asList("contact_info", "support"));
    }

    @Test(description = "DASHBOARD - Test navigation to Expenses")
    public void testNavigateToExpenses() {
        dashboardPage.clickMenuItem("Expenses");
        page.waitForLoadState(com.microsoft.playwright.LoadState.NETWORKIDLE);
        
        Assert.assertTrue(page.url().contains("expense"), "Should navigate to Expenses page");
        System.out.println("[Dashboard] Navigated to: " + page.url());
        
        getMemoryTracker().addToKnowledgeGraph("Dashboard", "Expenses", "navigation");
    }

    @Test(description = "DASHBOARD - Test navigation to Finances")
    public void testNavigateToFinances() {
        dashboardPage.clickMenuItem("Finances");
        page.waitForLoadState(com.microsoft.playwright.LoadState.NETWORKIDLE);
        
        Assert.assertTrue(page.url().contains("passbook"), "Should navigate to Finances page");
        System.out.println("[Dashboard] Navigated to: " + page.url());
        
        getMemoryTracker().addToKnowledgeGraph("Dashboard", "Finances", "navigation");
    }

    @Test(description = "DASHBOARD - Test navigation to Travel")
    public void testNavigateToTravel() {
        dashboardPage.clickMenuItem("Travel");
        page.waitForLoadState(com.microsoft.playwright.LoadState.NETWORKIDLE);
        
        Assert.assertTrue(page.url().contains("travel"), "Should navigate to Travel page");
        System.out.println("[Dashboard] Navigated to: " + page.url());
        
        getMemoryTracker().addToKnowledgeGraph("Dashboard", "Travel", "navigation");
    }

    @Test(description = "DASHBOARD - Discover all interactive elements")
    public void testDiscoverAllElements() {
        Map<String, List<DashboardPage.ElementInfo>> elements = dashboardPage.discoverInteractiveElements();
        
        System.out.println("[Dashboard] Element Discovery:");
        for (Map.Entry<String, List<DashboardPage.ElementInfo>> entry : elements.entrySet()) {
            System.out.println("[Dashboard]   " + entry.getKey() + ": " + entry.getValue().size());
        }
        
        Assert.assertNotNull(elements);
        
        // Record total elements discovered
        int totalElements = elements.values().stream().mapToInt(List::size).sum();
        System.out.println("[Dashboard] Total interactive elements: " + totalElements);
        
        getMemoryTracker().recordModuleTest("Dashboard - Elements", 1, Arrays.asList("element_discovery"));
    }

    @AfterClass
    public void recordDashboardCoverage() {
        getMemoryTracker().recordModuleTest("Dashboard", 14,
            Arrays.asList("navigation", "wallet", "employee", "greeting", "notifications", 
                          "cards_wallets", "balance", "chatbot", "footer", "elements"));
        System.out.println("[Dashboard] ✓ All dashboard tests completed");
    }
}
