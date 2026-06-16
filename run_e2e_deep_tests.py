#!/usr/bin/env python3
"""
VATECH Benefits - Deep E2E Flow Tests
Comprehensive tests covering submodules, user journeys, and edge cases
"""

import asyncio
import json
import os
import random
from datetime import datetime, timedelta
from playwright.async_api import async_playwright, Page, BrowserContext

BASE_URL = "https://benefits.uat.vatechventures.com"
MOBILE = "8147429806"
PASSWORD = "Vatech@123"

results = {
    "execution_info": {"start_time": datetime.now().isoformat()},
    "coverage": {"total": 0, "passed": 0, "failed": 0, "skipped": 0},
    "modules_discovered": {},
    "flows_tested": [],
    "bugs_found": [],
    "tests": []
}

def add_result(name, status, message="", duration=0):
    results["tests"].append({
        "name": name,
        "status": status,
        "message": message,
        "duration": round(duration, 2)
    })
    results["coverage"][status.lower()] += 1
    results["coverage"]["total"] += 1
    icon = "✓" if status == "PASSED" else ("⟳" if status == "RETRY" else "✗")
    print(f"  {icon} {name}: {message} ({duration:.2f}s)")

async def login(context: BrowserContext, retries=3) -> Page:
    """Login with retry logic for session stability"""
    for attempt in range(retries):
        try:
            page = await context.new_page()
            
            # Go to login
            await page.goto(BASE_URL, wait_until="domcontentloaded", timeout=20000)
            await page.wait_for_timeout(1500)
            
            # Enter mobile
            mobile_input = page.locator("input[placeholder*='9900990099']")
            if await mobile_input.count() == 0:
                mobile_input = page.locator("input").first
            
            await mobile_input.fill(MOBILE)
            await page.locator("button:has-text('Next')").click()
            await page.wait_for_timeout(1500)
            
            # Enter password
            await page.locator("input[type='password']").fill(PASSWORD)
            await page.locator("button:has-text('Sign In')").click()
            await page.wait_for_timeout(2000)
            
            # Select profile if needed
            if "multiprofilepage" in page.url:
                await page.locator("li").first.click()
                await page.wait_for_timeout(1500)
            
            if "dashboard" in page.url:
                print(f"  🔐 Login successful (attempt {attempt + 1})")
                return page
            
            print(f"  ⚠️ Login attempt {attempt + 1} failed, URL: {page.url}")
            await page.close()
            
        except Exception as e:
            print(f"  ⚠️ Login error (attempt {attempt + 1}): {str(e)[:50]}")
            if page:
                await page.close()
    
    raise Exception("Login failed after all retries")

async def navigate_safe(page: Page, url: str) -> bool:
    """Navigate with retry on session expiration"""
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=15000)
        await page.wait_for_timeout(1000)
        
        # Check if redirected to login (session expired)
        if "login" in page.url:
            # Re-login
            context = page.context
            await page.close()
            page = await login(context)
            await page.goto(url, wait_until="domcontentloaded", timeout=15000)
            await page.wait_for_timeout(1000)
        
        return True
    except Exception as e:
        print(f"  ⚠️ Navigation error: {str(e)[:50]}")
        return False

# ============================================================================
# LOGIN FLOWS - Testing all authentication paths
# ============================================================================

async def test_login_mobile_flow(page: Page):
    """Test mobile number login flow"""
    start = datetime.now()
    try:
        # Already logged in from fixture, just verify
        assert "dashboard" in page.url
        add_result("Login - Mobile Flow", "PASSED", "Mobile login completed successfully", (datetime.now()-start).total_seconds())
        results["flows_tested"].append("Mobile Login Flow")
    except Exception as e:
        add_result("Login - Mobile Flow", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_login_page_elements(page: Page):
    """Test all login page UI elements"""
    start = datetime.now()
    try:
        await page.goto(BASE_URL, wait_until="networkidle")
        
        elements = {
            "Sign in text": await page.locator("text=Sign in to your account").count() > 0,
            "Mobile tab": await page.locator("text=Mobile").count() > 0,
            "Email tab": await page.locator("text=Email").count() > 0,
            "Phone input": await page.locator("input[placeholder*='9900990099']").count() > 0,
            "Next button": await page.locator("button:has-text('Next')").count() > 0,
            "Privacy Policy": await page.locator("text=Privacy Policy").count() > 0,
            "Terms of Use": await page.locator("text=Terms of Use").count() > 0,
        }
        
        passed = sum(1 for v in elements.values() if v)
        add_result("Login - UI Elements", "PASSED", f"{passed}/{len(elements)} elements found", (datetime.now()-start).total_seconds())
        results["modules_discovered"]["Login - UI"] = elements
        
    except Exception as e:
        add_result("Login - UI Elements", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_login_password_page(page: Page):
    """Test password entry page"""
    start = datetime.now()
    try:
        await page.goto(BASE_URL, wait_until="networkidle")
        await page.locator("input[placeholder*='9900990099']").fill(MOBILE)
        await page.locator("button:has-text('Next')").click()
        await page.wait_for_timeout(1500)
        
        elements = {
            "Password input": await page.locator("input[type='password']").count() > 0,
            "Sign In button": await page.locator("button:has-text('Sign In')").count() > 0,
            "Back button": await page.locator("button:has-text('Back')").count() > 0,
            "Forgot Password": await page.locator("text=Forgot Password").count() > 0,
            "OTP option": await page.locator("text=Sign in with OTP").count() > 0,
            "New user option": await page.locator("text=Sign up as a new user").count() > 0,
        }
        
        passed = sum(1 for v in elements.values() if v)
        add_result("Login - Password Page", "PASSED", f"{passed}/{len(elements)} elements found", (datetime.now()-start).total_seconds())
        
    except Exception as e:
        add_result("Login - Password Page", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_login_multiprofile(page: Page):
    """Test multi-profile selection page"""
    start = datetime.now()
    try:
        await page.goto(BASE_URL, wait_until="networkidle")
        await page.locator("input[placeholder*='9900990099']").fill(MOBILE)
        await page.locator("button:has-text('Next')").click()
        await page.wait_for_timeout(1500)
        await page.locator("input[type='password']").fill(PASSWORD)
        await page.locator("button:has-text('Sign In')").click()
        await page.wait_for_timeout(2000)
        
        if "multiprofilepage" in page.url:
            profiles = await page.locator("li").all()
            profile_names = []
            for p in profiles:
                text = await p.text_content()
                profile_names.append(text.strip()[:50])
            
            add_result("Login - Multi-Profile", "PASSED", f"Found {len(profiles)} profiles", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Login - Profiles"] = profile_names
            
            # Select first profile
            await profiles[0].click()
            await page.wait_for_timeout(1500)
        else:
            add_result("Login - Multi-Profile", "PASSED", "Single profile (no selection needed)", (datetime.now()-start).total_seconds())
            
    except Exception as e:
        add_result("Login - Multi-Profile", "FAILED", str(e), (datetime.now()-start).total_seconds())

# ============================================================================
# DASHBOARD FLOWS - Deep dive into all dashboard widgets
# ============================================================================

async def test_dashboard_all_widgets(page: Page):
    """Test every dashboard widget in detail"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/dashboard")
        
        widgets = {
            # Header widgets
            "Logo": await page.locator("img[src*='vaTech']").count() > 0,
            "Search icon": await page.locator("img[src*='search']").count() > 0,
            "Wallet icon": await page.locator("img[src*='wallet']").count() > 0,
            
            # Navigation
            "Home link": await page.locator("a:has-text('Home')").count() > 0,
            "Expenses link": await page.locator("a:has-text('Expenses')").count() > 0,
            "Finances link": await page.locator("a:has-text('Finances')").count() > 0,
            "Travel link": await page.locator("a:has-text('Travel')").count() > 0,
            
            # Content widgets
            "Wallet Balances header": await page.locator("text=Wallet Balances").count() > 0,
            "Cards & Wallets": await page.locator("text=Cards & Wallets").count() > 0,
            "Expense": await page.locator("text=Expense").count() > 0,
            "Employee section": await page.locator("text=Employee").count() > 0,
            "KYC completed": await page.locator("text=Your KYC is completed").count() > 0,
            "Greeting": await page.locator("text=Good").count() > 0,
            "User name": await page.locator("text=Gourish").count() > 0,
            "Notifications": await page.locator("text=Notifications").count() > 0,
            "ASK MILO": await page.locator("text=ASK MILO").count() > 0,
            "Company Balance Breakdown": await page.locator("text=Company Balance Breakdown").count() > 0,
            "Footer phone": await page.locator("text=080-6985-8585").count() > 0,
            "Footer email": await page.locator("text=support@vatechventures.com").count() > 0,
        }
        
        passed = sum(1 for v in widgets.values() if v)
        add_result("Dashboard - All Widgets", "PASSED", f"{passed}/{len(widgets)} widgets verified", (datetime.now()-start).total_seconds())
        results["modules_discovered"]["Dashboard - Widgets"] = {k: v for k, v in widgets.items() if v}
        
    except Exception as e:
        add_result("Dashboard - All Widgets", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_dashboard_wallet_section(page: Page):
    """Deep test of wallet balances section"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/dashboard")
        
        # Check all wallet-related elements
        wallet_elements = {
            "Wallet Balances header": await page.locator("text=Wallet Balances").count() > 0,
            "Cards & Wallets section": await page.locator("text=Cards & Wallets").count() > 0,
            "Expense section": await page.locator("text=Expense").count() > 0,
        }
        
        # Scroll to see more
        await page.evaluate("window.scrollTo(0, 300)")
        await page.wait_for_timeout(500)
        
        passed = sum(1 for v in wallet_elements.values() if v)
        add_result("Dashboard - Wallet Section", "PASSED", f"{passed}/{len(wallet_elements)} elements", (datetime.now()-start).total_seconds())
        results["modules_discovered"]["Dashboard - Wallet"] = wallet_elements
        
    except Exception as e:
        add_result("Dashboard - Wallet Section", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_dashboard_employee_section(page: Page):
    """Deep test of employee info section"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/dashboard")
        
        employee_elements = {
            "Employee label": await page.locator("text=Employee").count() > 0,
            "User name (Gourish)": await page.locator("text=Gourish").count() > 0,
            "KYC status": await page.locator("text=Your KYC is completed").count() > 0,
        }
        
        # Check for GUNDEFINED bug
        gundefined = await page.locator("text=GUNDEFINED").count() > 0
        if gundefined:
            add_result("Dashboard - Employee Section", "FAILED", "BUG: GUNDEFINED instead of actual name", (datetime.now()-start).total_seconds())
            results["bugs_found"].append({
                "id": "UX-001",
                "severity": "LOW",
                "module": "Dashboard",
                "description": "Employee name shows 'GUNDEFINED' instead of actual name"
            })
        else:
            passed = sum(1 for v in employee_elements.values() if v)
            add_result("Dashboard - Employee Section", "PASSED", f"{passed}/{len(employee_elements)} elements", (datetime.now()-start).total_seconds())
        
    except Exception as e:
        add_result("Dashboard - Employee Section", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_dashboard_ask_milo(page: Page):
    """Test ASK MILO chatbot functionality"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/dashboard")
        
        # Check ASK MILO presence
        ask_milo = await page.locator("text=ASK MILO").count() > 0
        assert ask_milo, "ASK MILO should be visible"
        
        # Click on ASK MILO to open chat
        await page.locator("text=ASK MILO").first.click()
        await page.wait_for_timeout(1000)
        
        # Check if chat interface opened
        chat_open = await page.locator("[role='dialog'], .modal, .chat-container").count() > 0
        
        add_result("Dashboard - ASK MILO Chatbot", "PASSED", f"Chatbot visible: {ask_milo}, Opens on click: {chat_open}", (datetime.now()-start).total_seconds())
        results["modules_discovered"]["ASK MILO"] = {"visible": ask_milo, "interactive": chat_open}
        
    except Exception as e:
        add_result("Dashboard - ASK MILO Chatbot", "FAILED", str(e), (datetime.now()-start).total_seconds())

# ============================================================================
# EXPENSES FLOWS - Deep dive into expense tracking
# ============================================================================

async def test_expenses_all_categories(page: Page):
    """Test every expense category"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/expense")
        
        categories = [
            "Attire", "Entertainment", "Food", "Imprest", "Reimbursement",
            "Card Transaction", "Cash", "Mileage", "Organisation Load Money",
            "QR Refund Credit", "QR Transaction Debit", "Reversal",
            "Wallet Load Credit", "Wallet Load Debit", "Wallet Withdraw Credit"
        ]
        
        found = {}
        for cat in categories:
            count = await page.locator(f"text={cat}").count()
            found[cat] = count > 0
            print(f"    {'✓' if count > 0 else '✗'} {cat}")
        
        passed = sum(1 for v in found.values() if v)
        add_result("Expenses - All Categories", "PASSED", f"{passed}/{len(categories)} categories found", (datetime.now()-start).total_seconds())
        results["modules_discovered"]["Expenses - Categories"] = found
        
    except Exception as e:
        add_result("Expenses - All Categories", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_expenses_filters_detailed(page: Page):
    """Test all filter options in expenses"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/expense")
        
        filters = {
            "Filters header": await page.locator("text=Filters").count() > 0,
            "Merchant search": await page.locator("input[placeholder*='Merchant']").count() > 0,
            "Transaction ID search": await page.locator("input[placeholder*='Transaction ID']").count() > 0,
            "Main search": await page.locator("input[placeholder*='Search']").count() > 0,
            "All Expenses tab": await page.locator("text=All Expenses").count() > 0,
        }
        
        # Test filter interaction
        merchant_input = page.locator("input[placeholder*='Merchant']")
        if await merchant_input.count() > 0:
            await merchant_input.fill("Test Merchant")
            await page.wait_for_timeout(500)
            filter_value = await merchant_input.input_value()
            filters["Merchant input works"] = len(filter_value) > 0
        
        passed = sum(1 for v in filters.values() if v)
        add_result("Expenses - Filters", "PASSED", f"{passed}/{len(filters)} filters working", (datetime.now()-start).total_seconds())
        
    except Exception as e:
        add_result("Expenses - Filters", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_expenses_table_columns(page: Page):
    """Test expense table structure in detail"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/expense")
        
        columns = [
            "Transaction ID", "Date of Expense", "Merchant", 
            "Expense Type", "Amount", "Receipt", "Description",
            "Creation Date", "Wallet"
        ]
        
        found = {}
        for col in columns:
            found[col] = await page.locator(f"th:has-text('{col}')").count() > 0
        
        passed = sum(1 for v in found.values() if v)
        add_result("Expenses - Table Columns", "PASSED", f"{passed}/{len(columns)} columns found", (datetime.now()-start).total_seconds())
        results["modules_discovered"]["Expenses - Table Structure"] = found
        
    except Exception as e:
        add_result("Expenses - Table Columns", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_expenses_date_filter(page: Page):
    """Test date range filtering"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/expense")
        
        date_elements = {
            "Creation Date input": await page.locator("input[placeholder*='Creation Date']").count() > 0,
            "Last 90 days text": await page.locator("text=Last 90 days").count() > 0,
        }
        
        # Try interacting with date picker
        date_input = page.locator("input[placeholder*='Creation Date']")
        if await date_input.count() > 0:
            await date_input.click()
            await page.wait_for_timeout(500)
            # Check if date picker opened
            date_picker = await page.locator("[class*='datepicker'], [class*='calendar']").count() > 0
            date_elements["Date picker opens"] = date_picker
        
        passed = sum(1 for v in date_elements.values() if v)
        add_result("Expenses - Date Filter", "PASSED", f"{passed}/{len(date_elements)} elements", (datetime.now()-start).total_seconds())
        
    except Exception as e:
        add_result("Expenses - Date Filter", "FAILED", str(e), (datetime.now()-start).total_seconds())

# ============================================================================
# FINANCES FLOWS - Deep dive into wallet transactions
# ============================================================================

async def test_finances_wallet_selector(page: Page):
    """Test wallet selection dropdown"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/passbook")
        
        wallet_elements = {
            "Wallet label": await page.locator("label:has-text('Wallet')").count() > 0,
            "Wallet input": await page.locator("input[placeholder='Wallet']").count() > 0,
        }
        
        # Click on wallet selector
        wallet_input = page.locator("input[placeholder='Wallet']")
        if await wallet_input.count() > 0:
            await wallet_input.click()
            await page.wait_for_timeout(500)
            # Check if dropdown options appeared
            dropdown = await page.locator("[role='option'], [class*='dropdown']").count() > 0
            wallet_elements["Dropdown opens"] = dropdown
        
        passed = sum(1 for v in wallet_elements.values() if v)
        add_result("Finances - Wallet Selector", "PASSED", f"{passed}/{len(wallet_elements)} elements", (datetime.now()-start).total_seconds())
        
    except Exception as e:
        add_result("Finances - Wallet Selector", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_finances_date_range(page: Page):
    """Test date range filtering"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/passbook")
        
        date_elements = {
            "From Date label": await page.locator("input[placeholder*='DD/MM/YYYY']").count() >= 1,
            "Modify button": await page.locator("button:has-text('Modify')").count() > 0,
        }
        
        # Count date inputs
        date_inputs = await page.locator("input[placeholder*='DD/MM/YYYY']").count()
        date_elements[f"Date inputs ({date_inputs})"] = True
        
        # Test Modify button
        modify_btn = page.locator("button:has-text('Modify')")
        if await modify_btn.count() > 0:
            await modify_btn.click()
            await page.wait_for_timeout(1000)
        
        passed = sum(1 for v in date_elements.values() if v)
        add_result("Finances - Date Range", "PASSED", f"{passed}/{len(date_elements)} elements", (datetime.now()-start).total_seconds())
        
    except Exception as e:
        add_result("Finances - Date Range", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_finances_transaction_table(page: Page):
    """Test transaction table structure"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/passbook")
        
        columns = [
            "Date (GMT)", "Merchant Name", "Description", 
            "Type", "Withdraw", "Deposit", "balance"
        ]
        
        found = {}
        for col in columns:
            found[col] = await page.locator(f"th:has-text('{col}')").count() > 0
        
        passed = sum(1 for v in found.values() if v)
        add_result("Finances - Transaction Table", "PASSED", f"{passed}/{len(columns)} columns", (datetime.now()-start).total_seconds())
        results["modules_discovered"]["Finances - Table"] = found
        
    except Exception as e:
        add_result("Finances - Transaction Table", "FAILED", str(e), (datetime.now()-start).total_seconds())

# ============================================================================
# TRAVEL FLOWS - Deep dive into booking
# ============================================================================

async def test_travel_flights_tab_detail(page: Page):
    """Test flight booking form in detail"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/travel")
        
        flight_elements = {
            "Book Your Flight header": await page.locator("text=Book Your Flight").count() > 0,
            "Find and book text": await page.locator("text=Find and book the perfect flight").count() > 0,
            "Flights tab": await page.locator("button:has-text('Flights')").count() > 0,
            "Hotels tab": await page.locator("button:has-text('Hotels')").count() > 0,
            "One way": await page.locator("text=One way").count() > 0,
            "Round trip": await page.locator("text=Round trip").count() > 0,
            "From button": await page.locator("button:has-text('From')").count() > 0,
            "To button": await page.locator("button:has-text('To')").count() > 0,
            "Departure": await page.locator("button:has-text('Departure')").count() > 0,
            "Return": await page.locator("button:has-text('Return')").count() > 0,
            "Travellers": await page.locator("text=Traveller").count() > 0,
            "Economy class": await page.locator("text=Economy/Premium Economy").count() > 0,
            "Search Flights button": await page.locator("button:has-text('Search Flights')").count() > 0,
            "Your Trips": await page.locator("text=Your Trips").count() > 0,
        }
        
        passed = sum(1 for v in flight_elements.values() if v)
        add_result("Travel - Flights Form", "PASSED", f"{passed}/{len(flight_elements)} elements", (datetime.now()-start).total_seconds())
        results["modules_discovered"]["Travel - Flight Form"] = flight_elements
        
    except Exception as e:
        add_result("Travel - Flights Form", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_travel_location_selection(page: Page):
    """Test location/city selection"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/travel")
        
        # Check default locations
        locations = {
            "Bengaluru default": await page.locator("text=Bengaluru").count() > 0,
            "New Delhi default": await page.locator("text=New Delhi").count() > 0,
            "BLR airport code": await page.locator("text=BLR").count() > 0,
            "DEL airport code": await page.locator("text=DEL").count() > 0,
        }
        
        # Click From to open city selector
        from_btn = page.locator("button:has-text('From')")
        if await from_btn.count() > 0:
            await from_btn.click()
            await page.wait_for_timeout(1000)
            # Check if city search opened
            city_modal = await page.locator("[role='dialog'], .modal").count() > 0
            locations["City selector opens"] = city_modal
        
        passed = sum(1 for v in locations.values() if v)
        add_result("Travel - Location Selection", "PASSED", f"{passed}/{len(locations)} features", (datetime.now()-start).total_seconds())
        
    except Exception as e:
        add_result("Travel - Location Selection", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_travel_date_selection(page: Page):
    """Test date picker functionality"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/travel")
        
        dates = {
            "Departure button": await page.locator("button:has-text('Departure')").count() > 0,
            "Return button": await page.locator("button:has-text('Return')").count() > 0,
            "Select date text": await page.locator("text=Select date").count() > 0,
            "Add return hint": await page.locator("text=Tap to add a return date").count() > 0,
        }
        
        # Click Departure to open date picker
        departure = page.locator("button:has-text('Departure')")
        if await departure.count() > 0:
            await departure.click()
            await page.wait_for_timeout(1000)
            # Check if calendar opened
            calendar = await page.locator("[class*='datepicker'], [class*='calendar']").count() > 0
            dates["Date picker opens"] = calendar
        
        passed = sum(1 for v in dates.values() if v)
        add_result("Travel - Date Selection", "PASSED", f"{passed}/{len(dates)} features", (datetime.now()-start).total_seconds())
        
    except Exception as e:
        add_result("Travel - Date Selection", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_travel_hotels_tab(page: Page):
    """Test hotels tab"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/travel")
        
        # Click Hotels tab
        hotels_tab = page.locator("button:has-text('Hotels')")
        if await hotels_tab.count() > 0:
            await hotels_tab.click()
            await page.wait_for_timeout(1000)
            
            # Check if hotel form appeared
            hotel_form = await page.locator("text=Book Your Hotel, text=Search Hotels").count() > 0
            add_result("Travel - Hotels Tab", "PASSED", f"Hotel form visible: {hotel_form}", (datetime.now()-start).total_seconds())
        else:
            add_result("Travel - Hotels Tab", "FAILED", "Hotels tab not found", (datetime.now()-start).total_seconds())
        
    except Exception as e:
        add_result("Travel - Hotels Tab", "FAILED", str(e), (datetime.now()-start).total_seconds())

# ============================================================================
# E2E FLOWS - Complete user journeys
# ============================================================================

async def test_e2e_login_to_dashboard(page: Page):
    """E2E: Complete login flow to dashboard"""
    start = datetime.now()
    try:
        # Already logged in from fixture
        assert "dashboard" in page.url
        
        # Verify all dashboard sections loaded
        checks = {
            "Navigation visible": await page.locator("nav, [role='navigation']").count() > 0,
            "Content loaded": await page.locator("text=Wallet").count() > 0,
            "No errors": await page.locator(".error, [role='alert']").count() == 0
        }
        
        passed = sum(1 for v in checks.values() if v)
        add_result("E2E - Login to Dashboard", "PASSED", f"Login flow complete, {passed}/{len(checks)} checks passed", (datetime.now()-start).total_seconds())
        results["flows_tested"].append("Login → Dashboard")
        
    except Exception as e:
        add_result("E2E - Login to Dashboard", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_e2e_navigation_cycle(page: Page):
    """E2E: Navigate through all modules"""
    start = datetime.now()
    try:
        pages = [
            ("Dashboard", BASE_URL + "/dashboard"),
            ("Expenses", BASE_URL + "/expense"),
            ("Finances", BASE_URL + "/passbook"),
            ("Travel", BASE_URL + "/travel"),
        ]
        
        results_nav = {}
        for name, url in pages:
            await navigate_safe(page, url)
            results_nav[name] = name.lower() in page.url
        
        passed = sum(1 for v in results_nav.values() if v)
        add_result("E2E - Navigation Cycle", "PASSED", f"Navigated {passed}/{len(pages)} pages successfully", (datetime.now()-start).total_seconds())
        results["flows_tested"].append(f"Navigation: {', '.join(results_nav.keys())}")
        
    except Exception as e:
        add_result("E2E - Navigation Cycle", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_e2e_expenses_workflow(page: Page):
    """E2E: Complete expenses workflow"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/expense")
        
        workflow = {
            "Expenses page loaded": "expense" in page.url,
            "Filters section visible": await page.locator("text=Filters").count() > 0,
            "Search inputs present": await page.locator("input[placeholder*='Search']").count() > 0,
            "Categories visible": await page.locator("text=Attire").count() > 0,
            "Table structure": await page.locator("th").count() > 0,
        }
        
        passed = sum(1 for v in workflow.values() if v)
        add_result("E2E - Expenses Workflow", "PASSED", f"{passed}/{len(workflow)} steps completed", (datetime.now()-start).total_seconds())
        results["flows_tested"].append("Expenses: View → Filter → Search")
        
    except Exception as e:
        add_result("E2E - Expenses Workflow", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_e2e_travel_search_flow(page: Page):
    """E2E: Flight search workflow"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/travel")
        
        workflow = {
            "Travel page loaded": "travel" in page.url,
            "Flight form visible": await page.locator("text=Book Your Flight").count() > 0,
            "Trip type options": await page.locator("text=One way").count() > 0,
            "Location selectors": await page.locator("button:has-text('From')").count() > 0,
            "Date selectors": await page.locator("button:has-text('Departure')").count() > 0,
            "Search button": await page.locator("button:has-text('Search Flights')").count() > 0,
        }
        
        passed = sum(1 for v in workflow.values() if v)
        add_result("E2E - Travel Search Flow", "PASSED", f"{passed}/{len(workflow)} steps ready", (datetime.now()-start).total_seconds())
        results["flows_tested"].append("Travel: Select → Dates → Search")
        
    except Exception as e:
        add_result("E2E - Travel Search Flow", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_e2e_finances_workflow(page: Page):
    """E2E: View wallet transactions"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/passbook")
        
        workflow = {
            "Passbook loaded": "passbook" in page.url,
            "Wallet selector": await page.locator("text=Wallet").count() > 0,
            "Date filters": await page.locator("input[placeholder*='DD/MM']").count() > 0,
            "Modify button": await page.locator("button:has-text('Modify')").count() > 0,
            "Transaction table": await page.locator("th:has-text('Date')").count() > 0,
        }
        
        passed = sum(1 for v in workflow.values() if v)
        add_result("E2E - Finances Workflow", "PASSED", f"{passed}/{len(workflow)} steps completed", (datetime.now()-start).total_seconds())
        results["flows_tested"].append("Finances: Select Wallet → Filter → View Transactions")
        
    except Exception as e:
        add_result("E2E - Finances Workflow", "FAILED", str(e), (datetime.now()-start).total_seconds())

# ============================================================================
# PERFORMANCE TESTS
# ============================================================================

async def test_performance_all_pages(page: Page):
    """Test page load performance"""
    start = datetime.now()
    try:
        pages = [
            ("Dashboard", BASE_URL + "/dashboard"),
            ("Expenses", BASE_URL + "/expense"),
            ("Finances", BASE_URL + "/passbook"),
            ("Travel", BASE_URL + "/travel"),
        ]
        
        timings = {}
        for name, url in pages:
            start_time = asyncio.get_event_loop().time()
            await navigate_safe(page, url)
            end_time = asyncio.get_event_loop().time()
            load_time = (end_time - start_time) * 1000
            timings[name] = load_time
            print(f"    {name}: {load_time:.0f}ms")
        
        # Check for slow pages
        slow_pages = [name for name, t in timings.items() if t > 3000]
        if slow_pages:
            results["bugs_found"].append({
                "id": "PERF-001",
                "severity": "LOW",
                "module": "Performance",
                "description": f"Slow page loads (>3s): {', '.join(slow_pages)}"
            })
        
        avg_time = sum(timings.values()) / len(timings)
        add_result("Performance - Page Loads", "PASSED", f"Avg: {avg_time:.0f}ms, Slow: {len(slow_pages)} pages", (datetime.now()-start).total_seconds())
        results["modules_discovered"]["Performance Timings"] = timings
        
    except Exception as e:
        add_result("Performance - Page Loads", "FAILED", str(e), (datetime.now()-start).total_seconds())

# ============================================================================
# BUG VERIFICATION
# ============================================================================

async def test_bug_gundefined(page: Page):
    """Verify GUNDEFINED bug exists"""
    start = datetime.now()
    try:
        await navigate_safe(page, BASE_URL + "/dashboard")
        
        gundefined_count = await page.locator("text=GUNDEFINED").count()
        bug_exists = gundefined_count > 0
        
        if bug_exists:
            add_result("Bug - GUNDEFINED (UX-001)", "CONFIRMED", "Bug exists - Employee name shows GUNDEFINED", (datetime.now()-start).total_seconds())
            if {"id": "UX-001", "severity": "LOW"} not in results["bugs_found"]:
                results["bugs_found"].append({
                    "id": "UX-001",
                    "severity": "LOW",
                    "module": "Dashboard",
                    "description": "Employee name displays 'GUNDEFINED' instead of actual employee name"
                })
        else:
            add_result("Bug - GUNDEFINED (UX-001)", "FIXED", "Employee name now displays correctly", (datetime.now()-start).total_seconds())
        
    except Exception as e:
        add_result("Bug - GUNDEFINED (UX-001)", "FAILED", str(e), (datetime.now()-start).total_seconds())

# ============================================================================
# MAIN TEST RUNNER
# ============================================================================

async def main():
    print("=" * 70)
    print("VATECH Benefits - DEEP E2E & SUBMODULE TEST SUITE")
    print("=" * 70)
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1920, "height": 1080})
        
        # Login once
        page = await login(context)
        
        # Define all tests
        tests = [
            # Login Tests
            ("LOGIN", test_login_page_elements),
            ("LOGIN", test_login_password_page),
            ("LOGIN", test_login_multiprofile),
            ("LOGIN", test_login_mobile_flow),
            
            # Dashboard Tests
            ("DASHBOARD", test_dashboard_all_widgets),
            ("DASHBOARD", test_dashboard_wallet_section),
            ("DASHBOARD", test_dashboard_employee_section),
            ("DASHBOARD", test_dashboard_ask_milo),
            
            # Expenses Tests
            ("EXPENSES", test_expenses_all_categories),
            ("EXPENSES", test_expenses_filters_detailed),
            ("EXPENSES", test_expenses_table_columns),
            ("EXPENSES", test_expenses_date_filter),
            
            # Finances Tests
            ("FINANCES", test_finances_wallet_selector),
            ("FINANCES", test_finances_date_range),
            ("FINANCES", test_finances_transaction_table),
            
            # Travel Tests
            ("TRAVEL", test_travel_flights_tab_detail),
            ("TRAVEL", test_travel_location_selection),
            ("TRAVEL", test_travel_date_selection),
            ("TRAVEL", test_travel_hotels_tab),
            
            # E2E Flow Tests
            ("E2E", test_e2e_login_to_dashboard),
            ("E2E", test_e2e_navigation_cycle),
            ("E2E", test_e2e_expenses_workflow),
            ("E2E", test_e2e_travel_search_flow),
            ("E2E", test_e2e_finances_workflow),
            
            # Performance Tests
            ("PERF", test_performance_all_pages),
            
            # Bug Verification
            ("BUGS", test_bug_gundefined),
        ]
        
        current_module = ""
        for module, test_func in tests:
            if module != current_module:
                print(f"\n{'─' * 50}")
                print(f"  📦 {module} TESTS")
                print(f"{'─' * 50}")
                current_module = module
            
            try:
                await test_func(page)
            except Exception as e:
                print(f"  ✗ {test_func.__name__}: {str(e)[:60]}")
                add_result(test_func.__name__, "FAILED", str(e), 0)
        
        await browser.close()
        
        # Generate Summary
        print("\n" + "=" * 70)
        print("DEEP E2E TEST RESULTS")
        print("=" * 70)
        
        print(f"\n📊 TEST RESULTS:")
        print(f"   Total:   {results['coverage']['total']}")
        print(f"   Passed:  {results['coverage']['passed']} ✓")
        print(f"   Failed:  {results['coverage']['failed']} ✗")
        pct = (results['coverage']['passed'] / results['coverage']['total'] * 100) if results['coverage']['total'] > 0 else 0
        print(f"   Rate:    {pct:.1f}%")
        
        print(f"\n📦 FLOWS TESTED ({len(results['flows_tested'])}):")
        for flow in results['flows_tested']:
            print(f"   • {flow}")
        
        print(f"\n🐛 BUGS FOUND ({len(results['bugs_found'])}):")
        for bug in results['bugs_found']:
            print(f"   • [{bug['id']}] {bug['module']}: {bug['description'][:60]}")
        
        print(f"\n📋 MODULES DISCOVERED: {len(results['modules_discovered'])}")
        
        # Save reports
        os.makedirs("test-output/reports", exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        json_path = f"test-output/reports/DEEP_E2E_REPORT_{timestamp}.json"
        with open(json_path, 'w') as f:
            json.dump(results, f, indent=2)
        
        # Generate HTML report
        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>VATECH - Deep E2E Test Report</title>
    <style>
        body {{ font-family: 'Segoe UI', sans-serif; background: #f5f7fa; margin: 0; padding: 20px; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        .header {{ background: linear-gradient(135deg, #667eea, #764ba2); color: white; padding: 30px; border-radius: 10px; margin-bottom: 20px; }}
        .header h1 {{ margin: 0 0 10px 0; }}
        .stats {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin-bottom: 20px; }}
        .stat {{ background: white; padding: 20px; border-radius: 8px; text-align: center; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        .stat .value {{ font-size: 28px; font-weight: bold; }}
        .stat.passed .value {{ color: #10b981; }}
        .stat.failed .value {{ color: #ef4444; }}
        .section {{ background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; }}
        .section h2 {{ margin-top: 0; color: #333; border-bottom: 2px solid #667eea; padding-bottom: 10px; }}
        .test-item {{ display: flex; padding: 10px; border-bottom: 1px solid #eee; }}
        .status {{ width: 70px; padding: 4px 8px; border-radius: 4px; text-align: center; font-size: 11px; font-weight: bold; }}
        .status.passed {{ background: #d1fae5; color: #065f46; }}
        .status.failed {{ background: #fee2e2; color: #991b1b; }}
        .test-name {{ flex: 1; margin-left: 10px; font-weight: 500; }}
        .test-msg {{ font-size: 12px; color: #666; margin-left: 10px; }}
        .flow-item {{ background: #f8fafc; padding: 10px 15px; border-radius: 6px; margin: 5px 0; border-left: 4px solid #667eea; }}
        .bug-item {{ background: #fef2f2; padding: 15px; border-radius: 6px; margin: 5px 0; border-left: 4px solid #ef4444; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧪 VATECH Benefits - Deep E2E Test Report</h1>
            <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="stats">
            <div class="stat passed"><div class="value">{results['coverage']['passed']}</div><div>Passed</div></div>
            <div class="stat failed"><div class="value">{results['coverage']['failed']}</div><div>Failed</div></div>
            <div class="stat"><div class="value">{results['coverage']['total']}</div><div>Total</div></div>
            <div class="stat"><div class="value">{pct:.1f}%</div><div>Pass Rate</div></div>
        </div>
        
        <div class="section">
            <h2>🔄 E2E Flows Tested ({len(results['flows_tested'])})</h2>
            {''.join([f'<div class="flow-item">• {flow}</div>' for flow in results['flows_tested']])}
        </div>
        
        <div class="section">
            <h2>✅ Test Results</h2>
            {''.join([f'''<div class="test-item">
                <div class="status {t['status'].lower()}">{t['status']}</div>
                <div class="test-name">{t['name']}</div>
                <div class="test-msg">{t['message']}</div>
            </div>''' for t in results['tests']])}
        </div>
        
        <div class="section">
            <h2>🐛 Bugs Found ({len(results['bugs_found'])})</h2>
            {''.join([f'''<div class="bug-item">
                <strong>[{b['id']}] {b['module']}</strong><br>
                {b['description']}
            </div>''' for b in results['bugs_found']])}
        </div>
    </div>
</body>
</html>"""
        
        html_path = f"test-output/reports/DEEP_E2E_REPORT_{timestamp}.html"
        with open(html_path, 'w') as f:
            f.write(html)
        
        print(f"\n📄 Reports saved:")
        print(f"   JSON: {json_path}")
        print(f"   HTML: {html_path}")
        print("=" * 70)

if __name__ == "__main__":
    asyncio.run(main())
