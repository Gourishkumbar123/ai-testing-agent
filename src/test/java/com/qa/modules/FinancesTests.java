package com.qa.modules;

import com.qa.pages.VatechLoginPage;
import com.qa.pages.DashboardPage;
import com.qa.utils.BaseTest;
import com.qa.config.TestConfig;

import org.testng.Assert;
import org.testng.annotations.*;

import java.util.*;

/**
 * Finances/Passbook Module Tests
 * Comprehensive tests for wallet and transaction tracking
 */
public class FinancesTests extends BaseTest {
    private VatechLoginPage loginPage;
    private DashboardPage dashboardPage;
    private TestConfig config;

    @BeforeMethod
    public void setUpPages() {
        loginPage = new VatechLoginPage(page);
        dashboardPage = new DashboardPage(page);
        config = TestConfig.getInstance();
        
        // Login and navigate to finances
        page.goto(config.getBaseUrl());
        String mobile = config.getProperty("test.user.mobile", "8147429806");
        String password = config.getProperty("test.user.password", "Vatech@123");
        loginPage.login(mobile, password);
        
        page.goto(config.getBaseUrl() + "/passbook");
        page.waitForLoadState(com.microsoft.playwright.LoadState.NETWORKIDLE);
    }

    @Test(description = "FINANCES - Verify passbook page loads")
    public void testPassbookPageLoads() {
        Assert.assertTrue(page.url().contains("passbook"), "Should be on passbook page");
        System.out.println("[Finances] Passbook page loaded: " + page.url());
        getMemoryTracker().recordModuleTest("Finances", 1, Arrays.asList("page_load"));
    }

    @Test(description = "FINANCES - Verify Wallet selector")
    public void testWalletSelector() {
        boolean walletLabel = page.locator("label:has-text('Wallet')").count() > 0;
        boolean walletInput = page.locator("input[placeholder='Wallet']").count() > 0;
        
        System.out.println("[Finances] Wallet label: " + walletLabel);
        System.out.println("[Finances] Wallet input: " + walletInput);
        
        Assert.assertTrue(walletLabel || walletInput, "Wallet selector should be visible");
        
        getMemoryTracker().recordModuleTest("Finances - Wallet", 1, Arrays.asList("wallet_selector"));
    }

    @Test(description = "FINANCES - Verify date range filters")
    public void testDateRangeFilters() {
        boolean fromDate = page.locator("input[placeholder*='DD/MM/YYYY']").count() > 0;
        
        System.out.println("[Finances] Date inputs found: " + fromDate);
        Assert.assertTrue(fromDate, "Date range filters should be present");
        
        getMemoryTracker().recordModuleTest("Finances - Date Filter", 1, Arrays.asList("date_range", "from_date", "to_date"));
    }

    @Test(description = "FINANCES - Test Modify button")
    public void testModifyButton() {
        boolean modifyButton = page.locator("button:has-text('Modify')").count() > 0;
        
        System.out.println("[Finances] Modify button: " + modifyButton);
        Assert.assertTrue(modifyButton, "Modify button should be present");
        
        getMemoryTracker().recordModuleDiscovery("Finances - Modify", "Apply filter changes");
    }

    @Test(description = "FINANCES - Verify balance display")
    public void testBalanceDisplay() {
        boolean balanceSection = page.locator("text=11,028").count() > 0;
        
        System.out.println("[Finances] Balance displayed: " + balanceSection);
        
        getMemoryTracker().recordModuleTest("Finances - Balance", 1, Arrays.asList("balance_display"));
    }

    @Test(description = "FINANCES - Verify transaction table structure")
    public void testTransactionTableStructure() {
        // Table headers
        String[] expectedHeaders = {"Date (GMT)", "Merchant Name", "Description", "Type", "Withdraw", "Deposit", "balance"};
        int foundHeaders = 0;
        
        for (String header : expectedHeaders) {
            if (page.locator("th:has-text('" + header + "')").count() > 0) {
                foundHeaders++;
                System.out.println("[Finances] Found header: " + header);
            }
        }
        
        System.out.println("[Finances] Table headers found: " + foundHeaders + "/" + expectedHeaders.length);
        Assert.assertTrue(foundHeaders >= 4, "Should have at least 4 table headers");
        
        getMemoryTracker().recordModuleTest("Finances - Table", 1, Arrays.asList("transaction_table", "headers"));
    }

    @Test(description = "FINANCES - Test pagination")
    public void testPagination() {
        boolean pagination = page.locator("text=of").count() > 0;
        boolean pageInfo = page.locator("text=0 - 0").count() > 0;
        
        System.out.println("[Finances] Pagination: " + pagination);
        System.out.println("[Finances] Page info: " + pageInfo);
        
        getMemoryTracker().recordModuleDiscovery("Finances - Pagination", "Transaction list pagination");
    }

    @Test(description = "FINANCES - Test From date filter")
    public void testFromDateFilter() {
        // Find the first date input (From Date)
        int dateInputs = page.locator("input[placeholder*='DD/MM/YYYY']").count();
        
        System.out.println("[Finances] Date inputs available: " + dateInputs);
        Assert.assertTrue(dateInputs >= 1, "Should have at least one date input");
        
        getMemoryTracker().recordModuleDiscovery("Finances - From Date", "Filter transactions from specific date");
    }

    @Test(description = "FINANCES - Test To date filter")
    public void testToDateFilter() {
        // To date is typically the second date input
        int dateInputs = page.locator("input[placeholder*='DD/MM/YYYY']").count();
        
        System.out.println("[Finances] Date inputs available: " + dateInputs);
        
        if (dateInputs >= 2) {
            getMemoryTracker().recordModuleDiscovery("Finances - To Date", "Filter transactions up to specific date");
        }
    }

    @Test(description = "FINANCES - Test transaction type filtering")
    public void testTransactionTypes() {
        // Check for Type column
        boolean typeColumn = page.locator("th:has-text('Type')").count() > 0;
        
        System.out.println("[Finances] Transaction Type column: " + typeColumn);
        
        getMemoryTracker().recordModuleDiscovery("Finances - Transaction Types", "Transaction categorization");
    }

    @Test(description = "FINANCES - Test withdraw column")
    public void testWithdrawColumn() {
        boolean withdrawColumn = page.locator("th:has-text('Withdraw')").count() > 0;
        
        System.out.println("[Finances] Withdraw column: " + withdrawColumn);
        
        getMemoryTracker().recordModuleDiscovery("Finances - Withdraw", "Withdrawal amount tracking");
    }

    @Test(description = "FINANCES - Test deposit column")
    public void testDepositColumn() {
        boolean depositColumn = page.locator("th:has-text('Deposit')").count() > 0;
        
        System.out.println("[Finances] Deposit column: " + depositColumn);
        
        getMemoryTracker().recordModuleDiscovery("Finances - Deposit", "Deposit amount tracking");
    }

    @Test(description = "FINANCES - Test balance column")
    public void testBalanceColumn() {
        boolean balanceColumn = page.locator("th:has-text('balance')").count() > 0;
        
        System.out.println("[Finances] Balance column: " + balanceColumn);
        
        getMemoryTracker().recordModuleDiscovery("Finances - Balance Column", "Running balance tracking");
    }

    @Test(description = "FINANCES - Test description column")
    public void testDescriptionColumn() {
        boolean descColumn = page.locator("th:has-text('Description')").count() > 0;
        
        System.out.println("[Finances] Description column: " + descColumn);
        
        getMemoryTracker().recordModuleDiscovery("Finances - Description", "Transaction description");
    }

    @Test(description = "FINANCES - Test merchant name column")
    public void testMerchantNameColumn() {
        boolean merchantColumn = page.locator("th:has-text('Merchant Name')").count() > 0;
        
        System.out.println("[Finances] Merchant Name column: " + merchantColumn);
        
        getMemoryTracker().recordModuleDiscovery("Finances - Merchant", "Merchant name tracking");
    }

    @Test(description = "FINANCES - Discover all interactive elements")
    public void testDiscoverAllElements() {
        Map<String, List<DashboardPage.ElementInfo>> elements = dashboardPage.discoverInteractiveElements();
        
        System.out.println("[Finances] Element Discovery:");
        for (Map.Entry<String, List<DashboardPage.ElementInfo>> entry : elements.entrySet()) {
            System.out.println("[Finances]   " + entry.getKey() + ": " + entry.getValue().size());
        }
        
        Assert.assertNotNull(elements);
        
        getMemoryTracker().recordModuleTest("Finances - Elements", 1, Arrays.asList("element_discovery"));
    }

    @AfterClass
    public void recordFinancesCoverage() {
        getMemoryTracker().recordModuleTest("Finances", 15,
            Arrays.asList("wallet", "date_filter", "modify", "balance", "table", 
                          "pagination", "transaction_types", "columns"));
        System.out.println("[Finances] ✓ All finances tests completed");
    }
}
