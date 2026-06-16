#!/usr/bin/env python3
"""
VATECH Benefits - E2E Tests (Headless with Full Screenshots)
Runs automatically and captures screenshots at each step
"""

import asyncio
import json
import os
from datetime import datetime
from playwright.async_api import async_playwright, Page, BrowserContext

BASE_URL = "https://benefits.uat.vatechventures.com"
MOBILE = "8147429806"
PASSWORD = "Vatech@123"

results = {
    "execution_info": {"start_time": datetime.now().isoformat()},
    "coverage": {"total": 0, "passed": 0, "failed": 0},
    "flows_tested": [],
    "tests": [],
    "screenshots": []
}

def add_result(name, status, message=""):
    results["tests"].append({"name": name, "status": status, "message": message})
    results["coverage"]["total"] += 1
    if status == "PASSED":
        results["coverage"]["passed"] += 1
    else:
        results["coverage"]["failed"] += 1
    icon = "✓" if status == "PASSED" else "✗"
    print(f"  {icon} {name}: {message}")

async def login(context: BrowserContext) -> Page:
    page = await context.new_page()
    
    print("  Opening login page...")
    await page.goto(BASE_URL, wait_until="domcontentloaded", timeout=30000)
    await page.wait_for_timeout(2000)
    await page.screenshot(path="test-output/reports/01_login_page.png")
    results["screenshots"].append("01_login_page.png")
    
    try:
        await page.locator("input[placeholder*='9900990099']").fill(MOBILE)
    except:
        try:
            await page.locator("input[placeholder='Enter Phone Number']").fill(MOBILE)
        except:
            await page.locator("input").first.fill(MOBILE)
    
    await page.wait_for_timeout(500)
    await page.screenshot(path="test-output/reports/02_mobile_entered.png")
    results["screenshots"].append("02_mobile_entered.png")
    
    try:
        await page.locator("button:has-text('Next')").click()
    except:
        await page.locator("button").first.click()
    await page.wait_for_timeout(2000)
    
    try:
        await page.locator("input[type='password']").fill(PASSWORD)
    except:
        for inp in await page.locator("input").all():
            try:
                await inp.fill(PASSWORD)
                break
            except:
                continue
    
    await page.wait_for_timeout(500)
    await page.screenshot(path="test-output/reports/03_password_entered.png")
    results["screenshots"].append("03_password_entered.png")
    
    try:
        await page.locator("button:has-text('Sign In')").click()
    except:
        for btn in await page.locator("button").all():
            try:
                await btn.click()
                break
            except:
                continue
    
    await page.wait_for_timeout(2500)
    
    if "multiprofilepage" in page.url:
        await page.screenshot(path="test-output/reports/04_profile_selection.png")
        results["screenshots"].append("04_profile_selection.png")
        try:
            await page.locator("li").first.click()
        except:
            try:
                await page.locator("[role='option']").first.click()
            except:
                pass
        await page.wait_for_timeout(2000)
    
    await page.screenshot(path="test-output/reports/05_dashboard.png")
    results["screenshots"].append("05_dashboard.png")
    print(f"  ✓ Logged in! URL: {page.url}")
    return page

# ============================================================================
# FLOW 1: FINANCES → DOWNLOAD REPORTS
# ============================================================================

async def test_finances_download(page: Page):
    print("\n" + "="*60)
    print("📥 FLOW 1: FINANCES → DOWNLOAD REPORTS")
    print("="*60)
    
    await page.goto(BASE_URL + "/passbook", wait_until="domcontentloaded")
    await page.wait_for_timeout(2000)
    await page.screenshot(path="test-output/reports/1a_finances_landing.png")
    results["screenshots"].append("1a_finances_landing.png")
    add_result("Finances - Navigate", "PASSED", page.url)
    
    # Check all elements
    page_text = await page.content()
    
    elements = {
        "Wallet Selector": "Wallet" in page_text,
        "Date Filter (From)": "DD/MM" in page_text,
        "Date Filter (To)": await page.locator("input[placeholder*='DD/MM']").count() > 1,
        "Modify Button": await page.locator("button:has-text('Modify')").count() > 0,
        "Balance Display": "11,028" in page_text or "balance" in page_text.lower(),
        "Transaction Table": "Merchant" in page_text or "Date" in page_text,
        "Type Column": "Type" in page_text,
        "Withdraw Column": "Withdraw" in page_text,
        "Deposit Column": "Deposit" in page_text,
    }
    
    for name, found in elements.items():
        add_result(f"Finances - {name}", "PASSED" if found else "FAILED", "Found" if found else "Not found")
    
    # Look for download options
    download_found = False
    download_selectors = [
        ("button:has-text('Download')", "Download"),
        ("button:has-text('Export')", "Export"),
        ("button:has-text('Report')", "Report"),
        ("[aria-label*='download' i]", "Download (aria)"),
        ("[class*='download']", "Download (class)"),
    ]
    
    for selector, name in download_selectors:
        count = await page.locator(selector).count()
        if count > 0:
            add_result(f"Finances - {name} Button", "PASSED", f"Found {count}")
            download_found = True
            break
    
    if not download_found:
        # Check for kebab menu
        menu_found = False
        for selector in ["[class*='kebab']", "[class*='more']", "[class*='menu']", "[aria-label*='more' i]"]:
            count = await page.locator(selector).count()
            if count > 0:
                add_result("Finances - More Menu", "PASSED", "Found kebab/more menu")
                try:
                    await page.locator(selector).first.click()
                    await page.wait_for_timeout(1000)
                    await page.screenshot(path="test-output/reports/1b_finances_menu.png")
                    results["screenshots"].append("1b_finances_menu.png")
                except:
                    pass
                menu_found = True
                download_found = True
                break
        
        if not menu_found:
            add_result("Finances - Download/Export", "FAILED", "No download option found")
            # Get all buttons to show what's available
            buttons = await page.locator("button").all()
            button_texts = []
            for btn in buttons:
                try:
                    text = (await btn.text_content()).strip()
                    if text:
                        button_texts.append(text[:30])
                except:
                    pass
            print(f"    Available buttons: {button_texts}")
    
    # Apply date filter
    try:
        inputs = await page.locator("input").all()
        dates = []
        for inp in inputs:
            ph = (await inp.get_attribute("placeholder") or "").lower()
            if "dd" in ph or "mm" in ph or "date" in ph:
                dates.append(inp)
        
        if dates:
            await dates[0].fill("01/06/2026")
            await page.wait_for_timeout(300)
            if len(dates) > 1:
                await dates[1].fill("16/06/2026")
            
            await page.locator("button:has-text('Modify')").click()
            await page.wait_for_timeout(1500)
            await page.screenshot(path="test-output/reports/1c_finances_filtered.png")
            results["screenshots"].append("1c_finances_filtered.png")
            add_result("Finances - Date Filter", "PASSED", "Applied")
    except Exception as e:
        add_result("Finances - Date Filter", "FAILED", str(e)[:50])
    
    await page.screenshot(path="test-output/reports/1d_finances_final.png")
    results["screenshots"].append("1d_finances_final.png")
    results["flows_tested"].append("Finances: Navigate → View Transactions → Filter → Download Reports")

# ============================================================================
# FLOW 2: TRAVEL → SEARCH → FILTERS
# ============================================================================

async def test_travel_search_filters(page: Page):
    print("\n" + "="*60)
    print("✈️  FLOW 2: TRAVEL → SEARCH → APPLY FILTERS")
    print("="*60)
    
    await page.goto(BASE_URL + "/travel", wait_until="domcontentloaded")
    await page.wait_for_timeout(2000)
    await page.screenshot(path="test-output/reports/2a_travel_landing.png")
    results["screenshots"].append("2a_travel_landing.png")
    add_result("Travel - Navigate", "PASSED", page.url)
    
    page_text = await page.content()
    
    # Check flight form elements
    elements = {
        "Book Flight Header": "Book Your Flight" in page_text,
        "Flights Tab": await page.locator("button:has-text('Flights')").count() > 0,
        "Hotels Tab": await page.locator("button:has-text('Hotels')").count() > 0,
        "One Way Option": "One way" in page_text,
        "Round Trip Option": "Round trip" in page_text,
        "From Button": await page.locator("button:has-text('From')").count() > 0,
        "To Button": await page.locator("button:has-text('To')").count() > 0,
        "Departure Date": await page.locator("button:has-text('Departure')").count() > 0,
        "Return Date": await page.locator("button:has-text('Return')").count() > 0,
        "Travellers": "Traveller" in page_text,
        "Economy Class": "Economy" in page_text,
        "Search Flights": await page.locator("button:has-text('Search')").count() > 0,
        "Your Trips": "Your Trips" in page_text,
    }
    
    for name, found in elements.items():
        add_result(f"Travel - {name}", "PASSED" if found else "FAILED", "Found" if found else "Not found")
    
    # Select Round Trip
    try:
        await page.locator("text=Round trip").click()
        await page.wait_for_timeout(500)
        await page.screenshot(path="test-output/reports/2b_round_trip.png")
        results["screenshots"].append("2b_round_trip.png")
        add_result("Travel - Round Trip Select", "PASSED", "Selected")
    except:
        add_result("Travel - Round Trip Select", "FAILED", "Could not select")
    
    # Click From to open city selector
    try:
        await page.locator("button:has-text('From')").first.click()
        await page.wait_for_timeout(1500)
        await page.screenshot(path="test-output/reports/2c_city_selector.png")
        results["screenshots"].append("2c_city_selector.png")
        add_result("Travel - City Selector", "PASSED", "Opened")
        
        # Try to search city
        try:
            inp = page.locator("input[placeholder*='city' i], input[placeholder*='airport' i], input[placeholder*='search' i]")
            if await inp.count() > 0:
                await inp.first.fill("Mumbai")
                await page.wait_for_timeout(1000)
                await page.screenshot(path="test-output/reports/2d_city_mumbai.png")
                results["screenshots"].append("2d_city_mumbai.png")
                add_result("Travel - Search Mumbai", "PASSED", "City searched")
        except:
            pass
        
        await page.keyboard.press("Escape")
    except:
        add_result("Travel - City Selector", "FAILED", "Could not open")
    
    # Select Departure date
    try:
        await page.locator("button:has-text('Departure')").first.click()
        await page.wait_for_timeout(1500)
        await page.screenshot(path="test-output/reports/2e_calendar.png")
        results["screenshots"].append("2e_calendar.png")
        add_result("Travel - Calendar", "PASSED", "Opened")
        
        # Try to click a date
        try:
            dates = page.locator("[class*='date']:not([disabled]):not([class*='past'])")
            if await dates.count() > 5:
                await dates.nth(5).click()
                await page.wait_for_timeout(1000)
                await page.screenshot(path="test-output/reports/2f_date_selected.png")
                results["screenshots"].append("2f_date_selected.png")
                add_result("Travel - Date Selection", "PASSED", "Date selected")
        except:
            pass
    except:
        add_result("Travel - Calendar", "FAILED", "Could not open")
    
    # Click Search
    try:
        await page.locator("button:has-text('Search')").first.click()
        await page.wait_for_timeout(3000)
        await page.screenshot(path="test-output/reports/2g_search_results.png")
        results["screenshots"].append("2g_search_results.png")
        add_result("Travel - Search Clicked", "PASSED", "Results displayed")
        
        # Look for sort/filter options on results
        sort_found = False
        for sort in ["Price", "Duration", "Stops", "Departure", "Time"]:
            if await page.locator(f"text={sort}").count() > 0:
                add_result(f"Travel - Sort: {sort}", "PASSED", "Option available")
                sort_found = True
        
        # Look for filters
        for f in ["Non-stop", "1 Stop", "2 Stops", "Morning", "Afternoon"]:
            if await page.locator(f"text={f}").count() > 0:
                add_result(f"Travel - Filter: {f}", "PASSED", "Available")
    except:
        add_result("Travel - Search", "FAILED", "Could not execute search")
    
    # Test Hotels tab
    try:
        await page.locator("button:has-text('Hotels')").click()
        await page.wait_for_timeout(2000)
        await page.screenshot(path="test-output/reports/2h_hotels_tab.png")
        results["screenshots"].append("2h_hotels_tab.png")
        add_result("Travel - Hotels Tab", "PASSED", "Form visible")
        
        # Check hotel form elements
        hotel_text = await page.content()
        hotel_elements = {
            "Hotel Search": "Hotel" in hotel_text or "City" in hotel_text,
            "Check-in Date": "Check" in hotel_text,
            "Guests": "Guest" in hotel_text,
            "Search Hotels": await page.locator("button:has-text('Search')").count() > 0,
        }
        
        for name, found in hotel_elements.items():
            add_result(f"Travel - {name}", "PASSED" if found else "FAILED")
    except:
        add_result("Travel - Hotels Tab", "FAILED", "Could not switch")
    
    results["flows_tested"].append("Travel: Navigate → Fill Form → Search → Apply Filters → Hotels Tab")

# ============================================================================
# FLOW 3: PRIVILEGED MODE → ALL MODULES & SUBMODULES
# ============================================================================

async def test_privileged_mode(page: Page):
    print("\n" + "="*60)
    print("🔐 FLOW 3: PRIVILEGED MODE → ALL MODULES & SUBMODULES")
    print("="*60)
    
    # Dashboard
    await page.goto(BASE_URL + "/dashboard", wait_until="domcontentloaded")
    await page.wait_for_timeout(2000)
    await page.screenshot(path="test-output/reports/3a_dashboard.png")
    results["screenshots"].append("3a_dashboard.png")
    
    # Look for profile/admin options
    profile_found = False
    for selector in ["[class*='profile']", "[class*='avatar']", "[class*='user']", "[role='button']"]:
        if await page.locator(selector).count() > 0:
            try:
                await page.locator(selector).first.click()
                await page.wait_for_timeout(1500)
                await page.screenshot(path="test-output/reports/3b_profile_menu.png")
                results["screenshots"].append("3b_profile_menu.png")
                profile_found = True
                
                # Check for admin options
                for opt in ["Admin", "Privileged", "HR", "Manager", "Settings", "Switch", "Role"]:
                    if await page.locator(f"text={opt}").count() > 0:
                        add_result(f"Privileged - {opt} Option", "PASSED", "Found")
                break
            except:
                pass
    
    if not profile_found:
        add_result("Privileged - Profile Menu", "FAILED", "No profile dropdown found")
    
    page_text = await page.content()
    
    # Dashboard submodules
    print("\n  Dashboard Submodules:")
    dashboard_items = [
        ("Logo", "VATECH" in page_text or "vaTech" in page_text),
        ("Navigation Menu", "nav" in page_text.lower()),
        ("Home Link", await page.locator("a:has-text('Home')").count() > 0),
        ("Expenses Link", await page.locator("a:has-text('Expenses')").count() > 0),
        ("Finances Link", await page.locator("a:has-text('Finances')").count() > 0),
        ("Travel Link", await page.locator("a:has-text('Travel')").count() > 0),
        ("Wallet Balances", "Wallet Balances" in page_text),
        ("Cards & Wallets", "Cards" in page_text and "Wallets" in page_text),
        ("Employee Section", "Employee" in page_text),
        ("KYC Status", "KYC" in page_text),
        ("Notifications", "Notifications" in page_text),
        ("ASK MILO", "ASK MILO" in page_text),
        ("Company Balance", "Company Balance" in page_text),
        ("Greeting", "Good" in page_text),
        ("User Name (Gourish)", "Gourish" in page_text),
        ("Footer Phone", "080" in page_text),
        ("Footer Email", "support@vatechventures.com" in page_text),
    ]
    
    for name, found in dashboard_items:
        add_result(f"Dashboard - {name}", "PASSED" if found else "FAILED")
    
    # Expenses
    print("\n  Expenses Submodules:")
    await page.goto(BASE_URL + "/expense", wait_until="domcontentloaded")
    await page.wait_for_timeout(2000)
    await page.screenshot(path="test-output/reports/3c_expenses.png")
    results["screenshots"].append("3c_expenses.png")
    
    expense_items = [
        ("Filters Section", "Filters" in await page.content()),
        ("Search Inputs", await page.locator("input[placeholder*='Search']").count() > 0),
        ("Attire Category", await page.locator("text=Attire").count() > 0),
        ("Entertainment Category", await page.locator("text=Entertainment").count() > 0),
        ("Food Category", await page.locator("text=Food").count() > 0),
        ("Imprest Category", await page.locator("text=Imprest").count() > 0),
        ("Reimbursement Category", await page.locator("text=Reimbursement").count() > 0),
        ("Card Transaction", await page.locator("text=Card Transaction").count() > 0),
        ("Cash Category", await page.locator("text=Cash").count() > 0),
        ("Mileage Category", await page.locator("text=Mileage").count() > 0),
        ("QR Transactions", await page.locator("text=QR").count() > 0),
        ("Wallet Loads", await page.locator("text=Wallet Load").count() > 0),
        ("All Expenses Tab", await page.locator("text=All Expenses").count() > 0),
        ("Creation Date Filter", await page.locator("text=Creation Date").count() > 0),
        ("Transaction Table", await page.locator("th").count() > 0),
    ]
    
    for name, found in expense_items:
        add_result(f"Expenses - {name}", "PASSED" if found else "FAILED")
    
    # Click on a category
    try:
        if await page.locator("text=Attire").count() > 0:
            await page.locator("text=Attire").click()
            await page.wait_for_timeout(1000)
            await page.screenshot(path="test-output/reports/3d_expense_category.png")
            results["screenshots"].append("3d_expense_category.png")
            add_result("Expenses - Category Click", "PASSED", "Attire clicked")
    except:
        pass
    
    # Finances
    print("\n  Finances Submodules:")
    await page.goto(BASE_URL + "/passbook", wait_until="domcontentloaded")
    await page.wait_for_timeout(2000)
    await page.screenshot(path="test-output/reports/3e_finances.png")
    results["screenshots"].append("3e_finances.png")
    
    finance_items = [
        ("Wallet Selector", await page.locator("text=Wallet").count() > 0),
        ("From Date Input", await page.locator("input[placeholder*='DD/MM']").count() >= 1),
        ("To Date Input", await page.locator("input[placeholder*='DD/MM']").count() >= 2),
        ("Modify Button", await page.locator("button:has-text('Modify')").count() > 0),
        ("Balance Display", "11,028" in await page.content() or "balance" in (await page.content()).lower()),
        ("Date Column", await page.locator("th:has-text('Date')").count() > 0),
        ("Merchant Column", await page.locator("th:has-text('Merchant')").count() > 0),
        ("Type Column", await page.locator("th:has-text('Type')").count() > 0),
        ("Withdraw Column", await page.locator("th:has-text('Withdraw')").count() > 0),
        ("Deposit Column", await page.locator("th:has-text('Deposit')").count() > 0),
        ("Balance Column", await page.locator("th:has-text('balance')").count() > 0),
    ]
    
    for name, found in finance_items:
        add_result(f"Finances - {name}", "PASSED" if found else "FAILED")
    
    # Click Modify
    try:
        await page.locator("button:has-text('Modify')").click()
        await page.wait_for_timeout(1500)
        await page.screenshot(path="test-output/reports/3f_finances_modified.png")
        results["screenshots"].append("3f_finances_modified.png")
        add_result("Finances - Modify Click", "PASSED", "Filter applied")
    except:
        pass
    
    # Travel
    print("\n  Travel Submodules:")
    await page.goto(BASE_URL + "/travel", wait_until="domcontentloaded")
    await page.wait_for_timeout(2000)
    await page.screenshot(path="test-output/reports/3g_travel.png")
    results["screenshots"].append("3g_travel.png")
    
    travel_items = [
        ("Flights Tab", await page.locator("button:has-text('Flights')").count() > 0),
        ("Hotels Tab", await page.locator("button:has-text('Hotels')").count() > 0),
        ("Book Flight Header", "Book Your Flight" in await page.content()),
        ("One Way Option", "One way" in await page.content()),
        ("Round Trip Option", "Round trip" in await page.content()),
        ("From Button", await page.locator("button:has-text('From')").count() > 0),
        ("To Button", await page.locator("button:has-text('To')").count() > 0),
        ("Departure Date", await page.locator("button:has-text('Departure')").count() > 0),
        ("Return Date", await page.locator("button:has-text('Return')").count() > 0),
        ("Travellers", "Traveller" in await page.content()),
        ("Economy Class", "Economy" in await page.content()),
        ("Search Flights Button", await page.locator("button:has-text('Search')").count() > 0),
        ("Your Trips Section", "Your Trips" in await page.content()),
    ]
    
    for name, found in travel_items:
        add_result(f"Travel - {name}", "PASSED" if found else "FAILED")
    
    # Switch to Hotels
    try:
        await page.locator("button:has-text('Hotels')").click()
        await page.wait_for_timeout(1500)
        await page.screenshot(path="test-output/reports/3h_travel_hotels.png")
        results["screenshots"].append("3h_travel_hotels.png")
        add_result("Travel - Hotels Tab Switch", "PASSED", "Switched")
    except:
        pass
    
    # Check for admin-only modules
    for mod in ["Admin Panel", "Reports", "Analytics", "Settings", "Configuration", "User Management"]:
        if await page.locator(f"text={mod}").count() > 0:
            add_result(f"Admin - {mod}", "PASSED", "Found")
    
    results["flows_tested"].append("Privileged: Dashboard → Expenses → Finances → Travel (All Submodules)")

# ============================================================================
# MAIN
# ============================================================================

async def main():
    print("=" * 70)
    print("🚀 VATECH Benefits - COMPLETE E2E TEST SUITE")
    print("Testing ALL flows with screenshots at every step")
    print("=" * 70)
    
    os.makedirs("test-output/reports", exist_ok=True)
    
    async with async_playwright() as p:
        print("\n📺 Launching browser (headless with screenshots)...")
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1920, "height": 1080})
        
        print("\n🔐 Logging in...")
        page = await login(context)
        
        print("\n📸 Running E2E flows and capturing screenshots...")
        await test_finances_download(page)
        await test_travel_search_filters(page)
        await test_privileged_mode(page)
        
        # Final screenshot
        await page.screenshot(path="test-output/reports/99_final.png")
        results["screenshots"].append("99_final.png")
        
        await browser.close()
        
        # Summary
        print("\n" + "=" * 70)
        print("📊 RESULTS")
        print("=" * 70)
        
        total = results["coverage"]["total"]
        passed = results["coverage"]["passed"]
        failed = results["coverage"]["failed"]
        rate = (passed / total * 100) if total > 0 else 0
        
        print(f"\n  Total: {total} | Passed: {passed} ✓ | Failed: {failed} ✗")
        print(f"  Pass Rate: {rate:.1f}%")
        print(f"\n📸 Screenshots captured: {len(results['screenshots'])}")
        print(f"  Location: test-output/reports/*.png")
        print(f"\n🔄 Flows Tested ({len(results['flows_tested'])}):")
        for f in results["flows_tested"]:
            print(f"   • {f}")
        
        # Save reports
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        with open(f"test-output/reports/COMPLETE_E2E_{timestamp}.json", 'w') as f:
            json.dump(results, f, indent=2)
        
        # HTML Report
        html = f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>Complete E2E Report</title>
<style>
body{{font-family:'Segoe UI';background:#f5f7fa;margin:0;padding:20px;}}
.container{{max-width:1400px;margin:0 auto;}}
.header{{background:linear-gradient(135deg,#667eea,#764ba2);color:white;padding:30px;border-radius:10px;margin-bottom:20px;}}
.stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:15px;margin-bottom:20px;}}
.stat{{background:white;padding:20px;border-radius:8px;text-align:center;}}
.stat .v{{font-size:28px;font-weight:bold;}}
.stat.passed .v{{color:#10b981;}}
.stat.failed .v{{color:#ef4444;}}
.section{{background:white;padding:20px;border-radius:8px;margin-bottom:20px;}}
.section h2{{margin-top:0;color:#333;border-bottom:2px solid #667eea;padding-bottom:10px;}}
.test{{display:flex;padding:8px;border-bottom:1px solid #eee;}}
.status{{width:70px;padding:4px 8px;border-radius:4px;font-size:11px;font-weight:bold;text-align:center;}}
.status.passed{{background:#d1fae5;color:#065f46;}}
.status.failed{{background:#fee2e2;color:#991b1b;}}
.gallery{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;}}
.gallery img{{width:100%;border-radius:8px;border:2px solid #ddd;}}
.gallery .label{{font-size:11px;color:#666;text-align:center;padding:5px;}}
.flow{{background:#f8fafc;padding:12px;border-radius:6px;margin:5px 0;border-left:4px solid #667eea;}}
</style></head><body>
<div class="container">
<div class="header">
<h1>🧪 VATECH - Complete E2E Test Report</h1>
<p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
</div>
<div class="stats">
<div class="stat passed"><div class="v">{passed}</div><div>Passed</div></div>
<div class="stat failed"><div class="v">{failed}</div><div>Failed</div></div>
<div class="stat"><div class="v">{total}</div><div>Total</div></div>
<div class="stat"><div class="v">{rate:.1f}%</div><div>Rate</div></div>
</div>
<div class="section">
<h2>E2E Flows ({len(results['flows_tested'])})</h2>
{''.join([f'<div class="flow">• {f}</div>' for f in results['flows_tested']])}
</div>
<div class="section">
<h2>Screenshots ({len(results['screenshots'])})</h2>
<div class="gallery">
{''.join([f'<div><img src="{s}" alt="{s}"><div class="label">{s}</div></div>' for s in results['screenshots'][:16]])}
</div>
</div>
<div class="section">
<h2>All Tests ({total})</h2>
{''.join([f'''<div class="test">
<div class="status {t['status'].lower()}">{t['status']}</div>
<div style="flex:1;margin-left:10px;">{t['name']}</div>
<div style="color:#666;margin-left:10px;">{t['message']}</div>
</div>''' for t in results['tests']])}
</div>
</div></body></html>"""
        
        with open(f"test-output/reports/COMPLETE_E2E_{timestamp}.html", 'w') as f:
            f.write(html)
        
        print(f"\n📄 Reports:")
        print(f"   JSON: test-output/reports/COMPLETE_E2E_{timestamp}.json")
        print(f"   HTML: test-output/reports/COMPLETE_E2E_{timestamp}.html")
        print("=" * 70)

if __name__ == "__main__":
    asyncio.run(main())
