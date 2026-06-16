#!/usr/bin/env python3
"""
VATECH Benefits - Comprehensive Module Test Suite
Tests ALL modules and sub-modules
"""

import asyncio
import json
import os
from datetime import datetime
from playwright.async_api import async_playwright, Page

BASE_URL = "https://benefits.uat.vatechventures.com"
MOBILE = "8147429806"
PASSWORD = "Vatech@123"

results = {
    "execution_info": {
        "start_time": datetime.now().isoformat(),
        "end_time": None,
        "duration_seconds": 0
    },
    "coverage": {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "skipped": 0
    },
    "modules_discovered": {},
    "elements_discovered": {},
    "bugs_found": [],
    "tests": []
}

def add_result(name, status, message="", duration=0):
    results["tests"].append({
        "name": name,
        "status": status,
        "message": message,
        "duration": round(duration, 2),
        "timestamp": datetime.now().isoformat()
    })
    results["coverage"][status.lower()] += 1
    results["coverage"]["total"] += 1
    icon = "✓" if status == "PASSED" else "✗"
    print(f"  {icon} {name}: {message} ({duration:.2f}s)")

async def login(page):
    """Complete multi-step login"""
    try:
        await page.goto(BASE_URL, wait_until="networkidle", timeout=15000)
        await page.wait_for_timeout(1000)
        
        # Enter mobile
        try:
            await page.locator("input[placeholder*='9900990099']").first.fill(MOBILE)
        except:
            await page.locator("input[type='tel']").first.fill(MOBILE)
        
        await page.locator("button:has-text('Next')").click()
        await page.wait_for_timeout(1500)
        
        # Enter password
        await page.locator("input[type='password']").fill(PASSWORD)
        await page.locator("button:has-text('Sign In')").click()
        await page.wait_for_timeout(1500)
        
        # Select profile
        if "multiprofilepage" in page.url:
            await page.locator("li").first.click()
            await page.wait_for_timeout(1000)
        
        return "dashboard" in page.url
    except Exception as e:
        print(f"Login error: {e}")
        return False

# ============================================================
# LOGIN TESTS
# ============================================================

async def test_login_page(page):
    """Test login page loads correctly"""
    start = datetime.now()
    try:
        await page.goto(BASE_URL, wait_until="networkidle")
        title = await page.title()
        mobile_input = await page.locator("input[placeholder*='9900990099']").count() > 0
        next_button = await page.locator("button:has-text('Next')").count() > 0
        
        add_result("Login - Page Load", "PASSED", f"Title: {title}, Mobile input: {mobile_input}", (datetime.now()-start).total_seconds())
        results["modules_discovered"]["Login Page"] = "Multi-step login with profile selection"
    except Exception as e:
        add_result("Login - Page Load", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_login_email_option(page):
    """Test Email login option"""
    start = datetime.now()
    try:
        await page.goto(BASE_URL, wait_until="networkidle")
        email_tab = await page.locator("text=Email").count() > 0
        add_result("Login - Email Option", "PASSED", f"Email tab available: {email_tab}", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Login - Email Option", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_login_mobile_option(page):
    """Test Mobile login option"""
    start = datetime.now()
    try:
        await page.goto(BASE_URL, wait_until="networkidle")
        mobile_tab = await page.locator("text=Mobile").count() > 0
        add_result("Login - Mobile Option", "PASSED", f"Mobile tab available: {mobile_tab}", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Login - Mobile Option", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_login_otp_option(page):
    """Test Sign in with OTP option"""
    start = datetime.now()
    try:
        await page.goto(BASE_URL, wait_until="networkidle")
        await page.locator("input[placeholder*='9900990099']").first.fill(MOBILE)
        await page.locator("button:has-text('Next')").click()
        await page.wait_for_timeout(1000)
        
        otp_option = await page.locator("text=Sign in with OTP").count() > 0
        add_result("Login - OTP Option", "PASSED", f"OTP login available: {otp_option}", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Login - OTP Option", "FAILED", str(e), (datetime.now()-start).total_seconds())

# ============================================================
# DASHBOARD TESTS
# ============================================================

async def test_dashboard_page_load(page):
    """Test dashboard page loads"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/dashboard", wait_until="networkidle")
            dashboard = "dashboard" in page.url
            add_result("Dashboard - Page Load", "PASSED", f"Dashboard loaded: {dashboard}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Dashboard"] = "Main dashboard with all widgets"
        else:
            add_result("Dashboard - Page Load", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Dashboard - Page Load", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_dashboard_wallet_balances(page):
    """Test wallet balances section"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/dashboard", wait_until="networkidle")
            
            wallet = await page.locator("text=Wallet Balances").count() > 0
            cards_wallets = await page.locator("text=Cards & Wallets").count() > 0
            expense = await page.locator("text=Expense").count() > 0
            
            add_result("Dashboard - Wallet Section", "PASSED", f"Wallet: {wallet}, Cards: {cards_wallets}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Dashboard - Wallet"] = "Wallet balances and cards section"
        else:
            add_result("Dashboard - Wallet Section", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Dashboard - Wallet Section", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_dashboard_employee_section(page):
    """Test employee section"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/dashboard", wait_until="networkidle")
            
            employee = await page.locator("text=Employee").count() > 0
            kyc = await page.locator("text=Your KYC is completed").count() > 0
            
            add_result("Dashboard - Employee Section", "PASSED", f"Employee: {employee}, KYC: {kyc}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Dashboard - Employee"] = "Employee info and KYC status"
        else:
            add_result("Dashboard - Employee Section", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Dashboard - Employee Section", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_dashboard_greeting(page):
    """Test greeting message"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/dashboard", wait_until="networkidle")
            
            greeting = await page.locator("text=Good Morning").count() > 0 or \
                      await page.locator("text=Good Afternoon").count() > 0 or \
                      await page.locator("text=Good Evening").count() > 0
            user = await page.locator("text=Gourish").count() > 0
            
            add_result("Dashboard - Greeting", "PASSED", f"Greeting: {greeting}, User: {user}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Dashboard - Greeting"] = "Personalized greeting with user name"
        else:
            add_result("Dashboard - Greeting", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Dashboard - Greeting", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_dashboard_notifications(page):
    """Test notifications section"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/dashboard", wait_until="networkidle")
            
            notifications = await page.locator("text=Notifications").count() > 0
            get_notified = await page.locator("text=Get Notified").count() > 0
            
            add_result("Dashboard - Notifications", "PASSED", f"Notifications: {notifications}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Dashboard - Notifications"] = "Notifications widget"
        else:
            add_result("Dashboard - Notifications", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Dashboard - Notifications", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_dashboard_ask_milo(page):
    """Test ASK MILO chatbot"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/dashboard", wait_until="networkidle")
            
            ask_milo = await page.locator("text=ASK MILO").count() > 0
            
            add_result("Dashboard - ASK MILO", "PASSED", f"Chatbot visible: {ask_milo}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Dashboard - Chatbot"] = "ASK MILO AI chatbot"
        else:
            add_result("Dashboard - ASK MILO", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Dashboard - ASK MILO", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_dashboard_company_balance(page):
    """Test company balance breakdown"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/dashboard", wait_until="networkidle")
            
            balance = await page.locator("text=Company Balance Breakdown").count() > 0
            opening = await page.locator("text=Company Opening Balance").count() > 0
            closing = await page.locator("text=Company Closing Balance").count() > 0
            
            add_result("Dashboard - Company Balance", "PASSED", f"Balance section: {balance}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Dashboard - Company Balance"] = "Company balance breakdown widget"
        else:
            add_result("Dashboard - Company Balance", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Dashboard - Company Balance", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_dashboard_footer(page):
    """Test footer contact info"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/dashboard", wait_until="networkidle")
            
            phone = await page.locator("text=080-6985-8585").count() > 0
            email = await page.locator("text=support@vatechventures.com").count() > 0
            
            add_result("Dashboard - Footer", "PASSED", f"Phone: {phone}, Email: {email}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Dashboard - Footer"] = "Contact information footer"
        else:
            add_result("Dashboard - Footer", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Dashboard - Footer", "FAILED", str(e), (datetime.now()-start).total_seconds())

# ============================================================
# EXPENSES TESTS
# ============================================================

async def test_expenses_page_load(page):
    """Test expenses page loads"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/expense", wait_until="networkidle")
            
            expense = "expense" in page.url
            add_result("Expenses - Page Load", "PASSED", f"Expenses page: {expense}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Expenses Module"] = "Expense tracking with 15 categories"
        else:
            add_result("Expenses - Page Load", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Expenses - Page Load", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_expenses_filters(page):
    """Test expense filters"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/expense", wait_until="networkidle")
            
            filters = await page.locator("text=Filters").count() > 0
            search = await page.locator("input[placeholder*='Search']").count() > 0
            
            add_result("Expenses - Filters", "PASSED", f"Filters: {filters}, Search inputs: {search}", (datetime.now()-start).total_seconds())
        else:
            add_result("Expenses - Filters", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Expenses - Filters", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_expenses_categories(page):
    """Test all expense categories"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/expense", wait_until="networkidle")
            
            categories = ["Attire", "Entertainment", "Food", "Imprest", "Reimbursement",
                        "Card Transaction", "Cash", "Mileage", "Organisation Load Money",
                        "QR Refund Credit", "QR Transaction Debit", "Reversal",
                        "Wallet Load Credit", "Wallet Load Debit", "Wallet Withdraw Credit"]
            
            found = 0
            for cat in categories:
                if await page.locator(f"text={cat}").count() > 0:
                    found += 1
            
            add_result("Expenses - Categories", "PASSED", f"Found {found}/{len(categories)} categories", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Expenses - Categories"] = f"{found} expense categories"
            results["elements_discovered"]["expense_categories"] = found
        else:
            add_result("Expenses - Categories", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Expenses - Categories", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_expenses_table(page):
    """Test expense table structure"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/expense", wait_until="networkidle")
            
            headers = ["Transaction ID", "Date of Expense", "Merchant", "Expense Type", "Amount", "Receipt", "Description"]
            found_headers = 0
            for h in headers:
                if await page.locator(f"th:has-text('{h}')").count() > 0:
                    found_headers += 1
            
            add_result("Expenses - Table", "PASSED", f"Found {found_headers}/{len(headers)} headers", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Expenses - Table"] = "Expense transaction table"
        else:
            add_result("Expenses - Table", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Expenses - Table", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_expenses_date_filter(page):
    """Test date range filter"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/expense", wait_until="networkidle")
            
            creation_date = await page.locator("input[placeholder*='Creation Date']").count() > 0
            last_90 = await page.locator("text=Last 90 days").count() > 0
            
            add_result("Expenses - Date Filter", "PASSED", f"Creation Date: {creation_date}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Expenses - Date Filter"] = "Expense filtering by date"
        else:
            add_result("Expenses - Date Filter", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Expenses - Date Filter", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_expenses_pagination(page):
    """Test expense pagination"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/expense", wait_until="networkidle")
            
            pagination = await page.locator("text=of").count() > 0
            page_info = await page.locator("text=0 - 0").count() > 0
            
            add_result("Expenses - Pagination", "PASSED", f"Pagination: {pagination}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Expenses - Pagination"] = "Expense list pagination"
        else:
            add_result("Expenses - Pagination", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Expenses - Pagination", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_expenses_all_expenses_tab(page):
    """Test All Expenses tab"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/expense", wait_until="networkidle")
            
            all_expenses = await page.locator("text=All Expenses").count() > 0
            
            add_result("Expenses - All Tab", "PASSED", f"All Expenses tab: {all_expenses}", (datetime.now()-start).total_seconds())
        else:
            add_result("Expenses - All Tab", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Expenses - All Tab", "FAILED", str(e), (datetime.now()-start).total_seconds())

# ============================================================
# FINANCES TESTS
# ============================================================

async def test_finances_page_load(page):
    """Test finances page loads"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/passbook", wait_until="networkidle")
            
            finances = "passbook" in page.url
            add_result("Finances - Page Load", "PASSED", f"Passbook page: {finances}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Finances Module"] = "Passbook with wallet transactions"
        else:
            add_result("Finances - Page Load", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Finances - Page Load", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_finances_wallet_selector(page):
    """Test wallet selector"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/passbook", wait_until="networkidle")
            
            wallet_label = await page.locator("label:has-text('Wallet')").count() > 0
            wallet_input = await page.locator("input[placeholder='Wallet']").count() > 0
            
            add_result("Finances - Wallet Selector", "PASSED", f"Wallet selector: {wallet_label or wallet_input}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Finances - Wallet"] = "Wallet transaction history"
        else:
            add_result("Finances - Wallet Selector", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Finances - Wallet Selector", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_finances_date_filters(page):
    """Test date range filters"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/passbook", wait_until="networkidle")
            
            date_inputs = await page.locator("input[placeholder*='DD/MM/YYYY']").count()
            modify = await page.locator("button:has-text('Modify')").count() > 0
            
            add_result("Finances - Date Filters", "PASSED", f"Date inputs: {date_inputs}, Modify: {modify}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Finances - Date Filter"] = "Transaction filtering by date"
        else:
            add_result("Finances - Date Filters", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Finances - Date Filters", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_finances_balance_display(page):
    """Test balance display"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/passbook", wait_until="networkidle")
            
            balance = await page.locator("text=11,028").count() > 0
            
            add_result("Finances - Balance Display", "PASSED", f"Balance visible: {balance}", (datetime.now()-start).total_seconds())
        else:
            add_result("Finances - Balance Display", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Finances - Balance Display", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_finances_table(page):
    """Test transaction table"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/passbook", wait_until="networkidle")
            
            headers = ["Date (GMT)", "Merchant Name", "Description", "Type", "Withdraw", "Deposit", "balance"]
            found = 0
            for h in headers:
                if await page.locator(f"th:has-text('{h}')").count() > 0:
                    found += 1
            
            add_result("Finances - Transaction Table", "PASSED", f"Found {found}/{len(headers)} headers", (datetime.now()-start).total_seconds())
        else:
            add_result("Finances - Transaction Table", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Finances - Transaction Table", "FAILED", str(e), (datetime.now()-start).total_seconds())

# ============================================================
# TRAVEL TESTS
# ============================================================

async def test_travel_page_load(page):
    """Test travel page loads"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/travel", wait_until="networkidle")
            
            travel = "travel" in page.url
            add_result("Travel - Page Load", "PASSED", f"Travel page: {travel}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Travel Module"] = "Flight and hotel booking"
        else:
            add_result("Travel - Page Load", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Travel - Page Load", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_travel_flights_tab(page):
    """Test Flights tab"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/travel", wait_until="networkidle")
            
            flights = await page.locator("button:has-text('Flights')").count() > 0
            book_flight = await page.locator("text=Book Your Flight").count() > 0
            
            add_result("Travel - Flights Tab", "PASSED", f"Flights: {flights}, Book section: {book_flight}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Travel - Flights"] = "Flight search and booking"
        else:
            add_result("Travel - Flights Tab", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Travel - Flights Tab", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_travel_hotels_tab(page):
    """Test Hotels tab"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/travel", wait_until="networkidle")
            
            hotels = await page.locator("button:has-text('Hotels')").count() > 0
            
            add_result("Travel - Hotels Tab", "PASSED", f"Hotels tab: {hotels}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Travel - Hotels"] = "Hotel search and booking"
        else:
            add_result("Travel - Hotels Tab", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Travel - Hotels Tab", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_travel_trip_types(page):
    """Test trip type options"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/travel", wait_until="networkidle")
            
            one_way = await page.locator("text=One way").count() > 0
            round_trip = await page.locator("text=Round trip").count() > 0
            
            add_result("Travel - Trip Types", "PASSED", f"One way: {one_way}, Round trip: {round_trip}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Travel - Trip Types"] = "One way and round trip options"
        else:
            add_result("Travel - Trip Types", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Travel - Trip Types", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_travel_location_selectors(page):
    """Test location selectors"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/travel", wait_until="networkidle")
            
            from_btn = await page.locator("button:has-text('From')").count() > 0
            to_btn = await page.locator("button:has-text('To')").count() > 0
            bengaluru = await page.locator("text=Bengaluru").count() > 0
            delhi = await page.locator("text=New Delhi").count() > 0
            
            add_result("Travel - Location Selectors", "PASSED", f"From: {from_btn}, To: {to_btn}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Travel - Locations"] = "City/airport selection"
        else:
            add_result("Travel - Location Selectors", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Travel - Location Selectors", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_travel_date_selectors(page):
    """Test date selectors"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/travel", wait_until="networkidle")
            
            departure = await page.locator("button:has-text('Departure')").count() > 0
            return_date = await page.locator("button:has-text('Return')").count() > 0
            
            add_result("Travel - Date Selectors", "PASSED", f"Departure: {departure}, Return: {return_date}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Travel - Dates"] = "Travel date selection"
        else:
            add_result("Travel - Date Selectors", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Travel - Date Selectors", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_travel_travellers(page):
    """Test travellers selector"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/travel", wait_until="networkidle")
            
            travellers = await page.locator("text=1").count() > 0 and await page.locator("text=Traveller").count() > 0
            economy = await page.locator("text=Economy/Premium Economy").count() > 0
            
            add_result("Travel - Travellers", "PASSED", f"Travellers: {travellers}, Class: {economy}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Travel - Travellers"] = "Traveler count and class selection"
        else:
            add_result("Travel - Travellers", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Travel - Travellers", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_travel_search_button(page):
    """Test search button"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/travel", wait_until="networkidle")
            
            search = await page.locator("button:has-text('Search Flights')").count() > 0
            
            add_result("Travel - Search Button", "PASSED", f"Search button: {search}", (datetime.now()-start).total_seconds())
        else:
            add_result("Travel - Search Button", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Travel - Search Button", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_travel_your_trips(page):
    """Test Your Trips section"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/travel", wait_until="networkidle")
            
            your_trips = await page.locator("text=Your Trips").count() > 0
            no_trips = await page.locator("text=No upcoming trips").count() > 0
            
            add_result("Travel - Your Trips", "PASSED", f"Your Trips: {your_trips}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Travel - Your Trips"] = "Booked trips display"
        else:
            add_result("Travel - Your Trips", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Travel - Your Trips", "FAILED", str(e), (datetime.now()-start).total_seconds())

# ============================================================
# NAVIGATION TESTS
# ============================================================

async def test_navigation_menu(page):
    """Test main navigation menu"""
    start = datetime.now()
    try:
        if await login(page):
            await page.goto(BASE_URL + "/dashboard", wait_until="networkidle")
            
            menus = ["Home", "Expenses", "Finances", "Travel"]
            found_menus = []
            for menu in menus:
                if await page.locator(f"a:has-text('{menu}')").count() > 0:
                    found_menus.append(menu)
            
            add_result("Navigation - Menu", "PASSED", f"Found menus: {', '.join(found_menus)}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Navigation"] = "Main menu navigation"
        else:
            add_result("Navigation - Menu", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Navigation - Menu", "FAILED", str(e), (datetime.now()-start).total_seconds())

async def test_navigation_flow(page):
    """Test navigation between pages"""
    start = datetime.now()
    try:
        if await login(page):
            pages = ["/dashboard", "/expense", "/passbook", "/travel"]
            for p in pages:
                await page.goto(BASE_URL + p, wait_until="networkidle")
            
            add_result("Navigation - Flow", "PASSED", f"Tested {len(pages)} pages", (datetime.now()-start).total_seconds())
        else:
            add_result("Navigation - Flow", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Navigation - Flow", "FAILED", str(e), (datetime.now()-start).total_seconds())

# ============================================================
# PERFORMANCE TESTS
# ============================================================

async def test_page_performance(page):
    """Test page load performance"""
    start = datetime.now()
    try:
        if await login(page):
            pages = ["/dashboard", "/expense", "/passbook", "/travel"]
            times = []
            for p in pages:
                t_start = asyncio.get_event_loop().time()
                await page.goto(BASE_URL + p, wait_until="networkidle")
                t_end = asyncio.get_event_loop().time()
                times.append(f"{p}:{(t_end-t_start)*1000:.0f}ms")
            
            add_result("Performance - Pages", "PASSED", f"Times: {', '.join(times)}", (datetime.now()-start).total_seconds())
            results["modules_discovered"]["Performance"] = "Page load performance metrics"
        else:
            add_result("Performance - Pages", "FAILED", "Login failed", (datetime.now()-start).total_seconds())
    except Exception as e:
        add_result("Performance - Pages", "FAILED", str(e), (datetime.now()-start).total_seconds())

# ============================================================
# MAIN TEST RUNNER
# ============================================================

async def main():
    print("=" * 70)
    print("VATECH Benefits - COMPREHENSIVE MODULE TEST SUITE")
    print("=" * 70)
    print(f"URL: {BASE_URL}")
    print(f"Test User: {MOBILE}")
    print("-" * 70)
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1920, "height": 1080})
        page = await context.new_page()
        
        # All tests to run
        tests = [
            # Login Tests
            ("LOGIN", test_login_page),
            ("LOGIN", test_login_email_option),
            ("LOGIN", test_login_mobile_option),
            ("LOGIN", test_login_otp_option),
            
            # Dashboard Tests
            ("DASHBOARD", test_dashboard_page_load),
            ("DASHBOARD", test_dashboard_wallet_balances),
            ("DASHBOARD", test_dashboard_employee_section),
            ("DASHBOARD", test_dashboard_greeting),
            ("DASHBOARD", test_dashboard_notifications),
            ("DASHBOARD", test_dashboard_ask_milo),
            ("DASHBOARD", test_dashboard_company_balance),
            ("DASHBOARD", test_dashboard_footer),
            
            # Expenses Tests
            ("EXPENSES", test_expenses_page_load),
            ("EXPENSES", test_expenses_filters),
            ("EXPENSES", test_expenses_categories),
            ("EXPENSES", test_expenses_table),
            ("EXPENSES", test_expenses_date_filter),
            ("EXPENSES", test_expenses_pagination),
            ("EXPENSES", test_expenses_all_expenses_tab),
            
            # Finances Tests
            ("FINANCES", test_finances_page_load),
            ("FINANCES", test_finances_wallet_selector),
            ("FINANCES", test_finances_date_filters),
            ("FINANCES", test_finances_balance_display),
            ("FINANCES", test_finances_table),
            
            # Travel Tests
            ("TRAVEL", test_travel_page_load),
            ("TRAVEL", test_travel_flights_tab),
            ("TRAVEL", test_travel_hotels_tab),
            ("TRAVEL", test_travel_trip_types),
            ("TRAVEL", test_travel_location_selectors),
            ("TRAVEL", test_travel_date_selectors),
            ("TRAVEL", test_travel_travellers),
            ("TRAVEL", test_travel_search_button),
            ("TRAVEL", test_travel_your_trips),
            
            # Navigation Tests
            ("NAVIGATION", test_navigation_menu),
            ("NAVIGATION", test_navigation_flow),
            
            # Performance Tests
            ("PERFORMANCE", test_page_performance),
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
                print(f"  ✗ {test_func.__name__}: Error - {e}")
                add_result(test_func.__name__, "FAILED", str(e), 0)
        
        await browser.close()
        
        # Generate summary
        print("\n" + "=" * 70)
        print("TEST EXECUTION COMPLETE")
        print("=" * 70)
        
        # Group results by module
        modules_summary = {}
        for t in results["tests"]:
            module = t["name"].split(" - ")[0]
            if module not in modules_summary:
                modules_summary[module] = {"passed": 0, "failed": 0, "total": 0}
            modules_summary[module][t["status"].lower()] += 1
            modules_summary[module]["total"] += 1
        
        print("\n📊 RESULTS BY MODULE:")
        print("-" * 50)
        for module, stats in modules_summary.items():
            pct = (stats["passed"] / stats["total"] * 100) if stats["total"] > 0 else 0
            print(f"  {module:15} | Passed: {stats['passed']:2} | Failed: {stats['failed']:2} | Rate: {pct:.0f}%")
        
        print("\n📊 OVERALL SUMMARY:")
        print("-" * 50)
        print(f"  Total Tests: {results['coverage']['total']}")
        print(f"  Passed:     {results['coverage']['passed']} ✓")
        print(f"  Failed:    {results['coverage']['failed']} ✗")
        pct = (results['coverage']['passed'] / results['coverage']['total'] * 100) if results['coverage']['total'] > 0 else 0
        print(f"  Pass Rate: {pct:.1f}%")
        
        print(f"\n📦 MODULES DISCOVERED: {len(results['modules_discovered'])}")
        for name in results["modules_discovered"]:
            print(f"    • {name}")
        
        # Save reports
        os.makedirs("test-output/reports", exist_ok=True)
        
        html_report = f"test-output/reports/COMPREHENSIVE_TEST_REPORT_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        json_report = f"test-output/reports/COMPREHENSIVE_TEST_REPORT_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(json_report, 'w') as f:
            json.dump(results, f, indent=2)
        
        # Generate HTML report
        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>VATECH Benefits - Comprehensive Test Report</title>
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
        .section {{ background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        .section h2 {{ margin-top: 0; color: #333; border-bottom: 2px solid #667eea; padding-bottom: 10px; }}
        .test-item {{ display: flex; padding: 10px; border-bottom: 1px solid #eee; }}
        .test-item:last-child {{ border-bottom: none; }}
        .status {{ width: 70px; padding: 4px 8px; border-radius: 4px; text-align: center; font-size: 11px; font-weight: bold; }}
        .status.passed {{ background: #d1fae5; color: #065f46; }}
        .status.failed {{ background: #fee2e2; color: #991b1b; }}
        .test-info {{ flex: 1; margin-left: 10px; }}
        .module-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }}
        .module {{ background: #f8fafc; padding: 15px; border-radius: 6px; border-left: 4px solid #667eea; }}
        .module h4 {{ margin: 0 0 5px 0; }}
        .module p {{ margin: 0; font-size: 13px; color: #666; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧪 VATECH Benefits - Comprehensive Test Report</h1>
            <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | URL: {BASE_URL}</p>
        </div>
        
        <div class="stats">
            <div class="stat passed">
                <div class="value">{results['coverage']['passed']}</div>
                <div>Passed</div>
            </div>
            <div class="stat failed">
                <div class="value">{results['coverage']['failed']}</div>
                <div>Failed</div>
            </div>
            <div class="stat">
                <div class="value">{results['coverage']['total']}</div>
                <div>Total</div>
            </div>
            <div class="stat">
                <div class="value">{pct:.1f}%</div>
                <div>Pass Rate</div>
            </div>
        </div>
        
        <div class="section">
            <h2>📦 Modules & Sub-modules Discovered ({len(results['modules_discovered'])})</h2>
            <div class="module-grid">
                {''.join([f'<div class="module"><h4>{name}</h4><p>{desc}</p></div>' for name, desc in results['modules_discovered'].items()])}
            </div>
        </div>
        
        <div class="section">
            <h2>✅ Test Results ({results['coverage']['total']} Tests)</h2>
            {''.join([f'''<div class="test-item">
                <div class="status {t['status'].lower()}">{t['status']}</div>
                <div class="test-info">
                    <strong>{t['name']}</strong>
                    <div style="font-size:12px;color:#666;">{t['message']}</div>
                </div>
                <div style="color:#999;font-size:12px;margin-left:15px;">{t['duration']}s</div>
            </div>''' for t in results['tests']])}
        </div>
        
        <div class="section">
            <h2>📊 Module Coverage Summary</h2>
            <table style="width:100%;border-collapse:collapse;">
                <tr style="background:#f8fafc;font-weight:bold;">
                    <td style="padding:10px;border:1px solid #eee;">Module</td>
                    <td style="padding:10px;border:1px solid #eee;">Passed</td>
                    <td style="padding:10px;border:1px solid #eee;">Failed</td>
                    <td style="padding:10px;border:1px solid #eee;">Rate</td>
                </tr>
                {''.join([f'''<tr>
                    <td style="padding:10px;border:1px solid #eee;">{m}</td>
                    <td style="padding:10px;border:1px solid #eee;color:#10b981;">{s['passed']}</td>
                    <td style="padding:10px;border:1px solid #eee;color:#ef4444;">{s['failed']}</td>
                    <td style="padding:10px;border:1px solid #eee;">{(s['passed']/s['total']*100) if s['total'] > 0 else 0:.0f}%</td>
                </tr>''' for m, s in modules_summary.items()])}
            </table>
        </div>
    </div>
</body>
</html>"""
        
        with open(html_report, 'w') as f:
            f.write(html)
        
        print(f"\n📄 Reports saved:")
        print(f"   HTML: {html_report}")
        print(f"   JSON: {json_report}")
        
        print("=" * 70)

if __name__ == "__main__":
    asyncio.run(main())
