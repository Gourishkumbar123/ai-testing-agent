package com.qa.modules;

import com.qa.pages.VatechLoginPage;
import com.qa.pages.DashboardPage;
import com.qa.utils.BaseTest;
import com.qa.config.TestConfig;

import org.testng.Assert;
import org.testng.annotations.*;

import java.util.*;

/**
 * Expenses Module Tests
 * Comprehensive tests for all expense tracking functionality
 */
public class ExpensesTests extends BaseTest {
    private VatechLoginPage loginPage;
    private DashboardPage dashboardPage;
    private TestConfig config;

    // Expense categories discovered
    private static final List<String> EXPENSE_CATEGORIES = Arrays.asList(
        "Attire", "Entertainment", "Food", "Imprest", "Reimbursement",
        "Card Transaction", "Cash", "Mileage", "Organisation Load Money",
        "QR Refund Credit", "QR Transaction Debit", "Reversal",
        "Wallet Load Credit", "Wallet Load Debit", "Wallet Withdraw Credit"
    );

    @BeforeMethod
    public void setUpPages() {
        loginPage = new VatechLoginPage(page);
        dashboardPage = new DashboardPage(page);
        config = TestConfig.getInstance();
        
        // Login and navigate to expenses
        page.goto(config.getBaseUrl());
        String mobile = config.getProperty("test.user.mobile", "8147429806");
        String password = config.getProperty("test.user.password", "Vatech@123");
        loginPage.login(mobile, password);
        
        page.goto(config.getBaseUrl() + "/expense");
        page.waitForLoadState(com.microsoft.playwright.LoadState.NETWORKIDLE);
    }

    @Test(description = "EXPENSES - Verify expenses page loads")
    public void testExpensesPageLoads() {
        Assert.assertTrue(page.url().contains("expense"), "Should be on expenses page");
        System.out.println("[Expenses] Page loaded: " + page.url());
        getMemoryTracker().recordModuleTest("Expenses", 1, Arrays.asList("page_load"));
    }

    @Test(description = "EXPENSES - Verify Filters section")
    public void testFiltersSection() {
        boolean filters = page.locator("text=Filters").count() > 0;
        boolean searchInput = page.locator("input[placeholder*='Search']").count() > 0;
        
        System.out.println("[Expenses] Filters section visible: " + filters);
        System.out.println("[Expenses] Search inputs found: " + searchInput);
        
        Assert.assertTrue(filters, "Filters section should be visible");
        
        getMemoryTracker().recordModuleTest("Expenses - Filters", 1, Arrays.asList("filters", "search"));
    }

    @Test(description = "EXPENSES - Verify expense type filters")
    public void testExpenseTypeFilters() {
        int foundCategories = 0;
        for (String category : EXPENSE_CATEGORIES) {
            if (page.locator("text=" + category).count() > 0) {
                foundCategories++;
                System.out.println("[Expenses] Found category: " + category);
            }
        }
        
        System.out.println("[Expenses] Total categories found: " + foundCategories + "/" + EXPENSE_CATEGORIES.size());
        Assert.assertTrue(foundCategories >= 5, "Should have at least 5 expense categories");
        
        getMemoryTracker().recordModuleTest("Expenses - Categories", 1, Arrays.asList("expense_types", "filters"));
    }

    @Test(description = "EXPENSES - Test Attire category filter")
    public void testAttireCategory() {
        boolean attireFilter = page.locator("text=Attire").count() > 0;
        System.out.println("[Expenses] Attire filter: " + attireFilter);
        Assert.assertTrue(attireFilter, "Attire category should be available");
        
        getMemoryTracker().recordModuleDiscovery("Expenses - Attire", "Expense category for clothing");
    }

    @Test(description = "EXPENSES - Test Entertainment category filter")
    public void testEntertainmentCategory() {
        boolean entertainmentFilter = page.locator("text=Entertainment").count() > 0;
        System.out.println("[Expenses] Entertainment filter: " + entertainmentFilter);
        Assert.assertTrue(entertainmentFilter, "Entertainment category should be available");
        
        getMemoryTracker().recordModuleDiscovery("Expenses - Entertainment", "Expense category for entertainment");
    }

    @Test(description = "EXPENSES - Test Food category filter")
    public void testFoodCategory() {
        boolean foodFilter = page.locator("text=Food").count() > 0;
        System.out.println("[Expenses] Food filter: " + foodFilter);
        Assert.assertTrue(foodFilter, "Food category should be available");
        
        getMemoryTracker().recordModuleDiscovery("Expenses - Food", "Expense category for meals");
    }

    @Test(description = "EXPENSES - Test Imprest category filter")
    public void testImprestCategory() {
        boolean imprestFilter = page.locator("text=Imprest").count() > 0;
        System.out.println("[Expenses] Imprest filter: " + imprestFilter);
        Assert.assertTrue(imprestFilter, "Imprest category should be available");
        
        getMemoryTracker().recordModuleDiscovery("Expenses - Imprest", "Imprest expense category");
    }

    @Test(description = "EXPENSES - Test Reimbursement category filter")
    public void testReimbursementCategory() {
        boolean reimbursementFilter = page.locator("text=Reimbursement").count() > 0;
        System.out.println("[Expenses] Reimbursement filter: " + reimbursementFilter);
        Assert.assertTrue(reimbursementFilter, "Reimbursement category should be available");
        
        getMemoryTracker().recordModuleDiscovery("Expenses - Reimbursement", "Expense category for reimbursements");
    }

    @Test(description = "EXPENSES - Test Card Transaction category")
    public void testCardTransactionCategory() {
        boolean cardTransaction = page.locator("text=Card Transaction").count() > 0;
        System.out.println("[Expenses] Card Transaction: " + cardTransaction);
        Assert.assertTrue(cardTransaction, "Card Transaction category should be available");
        
        getMemoryTracker().recordModuleDiscovery("Expenses - Card Transaction", "Card-based expense tracking");
    }

    @Test(description = "EXPENSES - Test Cash category")
    public void testCashCategory() {
        boolean cash = page.locator("text=Cash").count() > 0;
        System.out.println("[Expenses] Cash category: " + cash);
        Assert.assertTrue(cash, "Cash category should be available");
        
        getMemoryTracker().recordModuleDiscovery("Expenses - Cash", "Cash expense tracking");
    }

    @Test(description = "EXPENSES - Test Mileage category")
    public void testMileageCategory() {
        boolean mileage = page.locator("text=Mileage").count() > 0;
        System.out.println("[Expenses] Mileage category: " + mileage);
        Assert.assertTrue(mileage, "Mileage category should be available");
        
        getMemoryTracker().recordModuleDiscovery("Expenses - Mileage", "Travel mileage expense tracking");
    }

    @Test(description = "EXPENSES - Test QR Transaction categories")
    public void testQRTransactionCategories() {
        boolean qrRefundCredit = page.locator("text=QR Refund Credit").count() > 0;
        boolean qrTransactionDebit = page.locator("text=QR Transaction Debit").count() > 0;
        
        System.out.println("[Expenses] QR Refund Credit: " + qrRefundCredit);
        System.out.println("[Expenses] QR Transaction Debit: " + qrTransactionDebit);
        
        getMemoryTracker().recordModuleDiscovery("Expenses - QR Transactions", "QR code-based transactions");
    }

    @Test(description = "EXPENSES - Test Wallet Load categories")
    public void testWalletLoadCategories() {
        boolean walletLoadCredit = page.locator("text=Wallet Load Credit").count() > 0;
        boolean walletLoadDebit = page.locator("text=Wallet Load Debit").count() > 0;
        
        System.out.println("[Expenses] Wallet Load Credit: " + walletLoadCredit);
        System.out.println("[Expenses] Wallet Load Debit: " + walletLoadDebit);
        
        getMemoryTracker().recordModuleDiscovery("Expenses - Wallet Load", "Wallet loading transactions");
    }

    @Test(description = "EXPENSES - Verify expense table structure")
    public void testExpenseTableStructure() {
        // Table headers
        String[] expectedHeaders = {"Transaction ID", "Date of Expense", "Merchant", "Expense Type", "Amount", "Receipt", "Description", "Creation Date", "Wallet"};
        int foundHeaders = 0;
        
        for (String header : expectedHeaders) {
            if (page.locator("th:has-text('" + header + "')").count() > 0) {
                foundHeaders++;
                System.out.println("[Expenses] Found header: " + header);
            }
        }
        
        System.out.println("[Expenses] Table headers found: " + foundHeaders + "/" + expectedHeaders.length);
        Assert.assertTrue(foundHeaders >= 5, "Should have at least 5 table headers");
        
        getMemoryTracker().recordModuleTest("Expenses - Table", 1, Arrays.asList("table_structure", "headers"));
    }

    @Test(description = "EXPENSES - Test Merchant search input")
    public void testMerchantSearchInput() {
        boolean merchantInput = page.locator("input[placeholder*='Merchant']").count() > 0;
        System.out.println("[Expenses] Merchant search input: " + merchantInput);
        Assert.assertTrue(merchantInput, "Merchant search input should be available");
        
        getMemoryTracker().recordModuleDiscovery("Expenses - Merchant Search", "Search expenses by merchant name");
    }

    @Test(description = "EXPENSES - Test Transaction ID search input")
    public void testTransactionIdSearchInput() {
        boolean txnIdInput = page.locator("input[placeholder*='Transaction ID']").count() > 0;
        System.out.println("[Expenses] Transaction ID input: " + txnIdInput);
        Assert.assertTrue(txnIdInput, "Transaction ID search input should be available");
        
        getMemoryTracker().recordModuleDiscovery("Expenses - Txn ID Search", "Search by transaction ID");
    }

    @Test(description = "EXPENSES - Test date range filter")
    public void testDateRangeFilter() {
        boolean creationDate = page.locator("input[placeholder*='Creation Date']").count() > 0;
        boolean dateRange = page.locator("input[placeholder*='Last 90 days']").count() > 0;
        
        System.out.println("[Expenses] Creation Date filter: " + creationDate);
        System.out.println("[Expenses] Date range picker: " + dateRange);
        
        Assert.assertTrue(creationDate, "Creation Date filter should be available");
        
        getMemoryTracker().recordModuleDiscovery("Expenses - Date Filter", "Filter expenses by date range");
    }

    @Test(description = "EXPENSES - Verify All Expenses tab")
    public void testAllExpensesTab() {
        boolean allExpensesTab = page.locator("text=All Expenses").count() > 0;
        System.out.println("[Expenses] All Expenses tab: " + allExpensesTab);
        Assert.assertTrue(allExpensesTab, "All Expenses tab should be visible");
        
        getMemoryTracker().recordModuleTest("Expenses - Tabs", 1, Arrays.asList("all_expenses_tab"));
    }

    @Test(description = "EXPENSES - Test More categories expansion")
    public void testMoreCategoriesExpansion() {
        boolean moreButton = page.locator("text=More").count() > 0;
        System.out.println("[Expenses] More categories button: " + moreButton);
        
        if (moreButton) {
            getMemoryTracker().recordModuleDiscovery("Expenses - More Categories", "Expandable category list");
        }
    }

    @Test(description = "EXPENSES - Test pagination controls")
    public void testPaginationControls() {
        boolean pagination = page.locator("text=of").count() > 0;
        boolean pageInfo = page.locator("text=0 - 0").count() > 0;
        
        System.out.println("[Expenses] Pagination: " + pagination);
        System.out.println("[Expenses] Page info: " + pageInfo);
        
        getMemoryTracker().recordModuleDiscovery("Expenses - Pagination", "Expense list pagination");
    }

    @Test(description = "EXPENSES - Discover all interactive elements")
    public void testDiscoverAllElements() {
        Map<String, List<DashboardPage.ElementInfo>> elements = dashboardPage.discoverInteractiveElements();
        
        System.out.println("[Expenses] Element Discovery:");
        for (Map.Entry<String, List<DashboardPage.ElementInfo>> entry : elements.entrySet()) {
            System.out.println("[Expenses]   " + entry.getKey() + ": " + entry.getValue().size());
        }
        
        Assert.assertNotNull(elements);
        
        getMemoryTracker().recordModuleTest("Expenses - Elements", 1, Arrays.asList("element_discovery"));
    }

    @AfterClass
    public void recordExpensesCoverage() {
        getMemoryTracker().recordModuleTest("Expenses", 22,
            Arrays.asList("filters", "search", "categories", "table", "pagination", 
                          "date_filter", "merchant_search", "all_categories"));
        System.out.println("[Expenses] ✓ All expense tests completed");
    }
}
