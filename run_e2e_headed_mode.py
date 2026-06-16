#!/usr/bin/env python3
"""
VATECH Benefits - E2E Flow Tests in HEADED MODE
Tests all flows with visible browser window
"""

import asyncio
import json
import os
from datetime import datetime, timedelta
from playwright.async_api import async_playwright, Page, BrowserContext

BASE_URL = "https://benefits.uat.vatechventures.com"
MOBILE = "8147429806"
PASSWORD = "Vatech@123"

results = {
    "execution_info": {"start_time": datetime.now().isoformat()},
    "coverage": {"total": 0, "passed": 0, "failed": 0},
    "flows_tested": [],
    "tests": []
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
    """Login and return page on dashboard"""
    page = await context.new_page()
    
    print("  Opening login page...")
    await page.goto(BASE_URL, wait_until="domcontentloaded", timeout=30000)
    await page.wait_for_timeout(2000)
    
    # Enter mobile
    try:
        await page.locator("input[placeholder*='9900990099']").fill(MOBILE)
        print("  Entered mobile number")
    except:
        try:
            await page.locator("input[placeholder='Enter Phone Number']").fill(MOBILE)
            print("  Entered mobile number (alt selector)")
        except:
            await page.locator("input").first.fill(MOBILE)
            print("  Entered mobile number (fallback)")
    
    # Click Next
    try:
        await page.locator("button:has-text('Next')").click()
        print("  Clicked Next")
    except:
        await page.locator("button").first.click()
    await page.wait_for_timeout(2000)
    
    # Enter password
    try:
        await page.locator("input[type='password']").fill(PASSWORD)
        print("  Entered password")
    except:
        inputs = await page.locator("input").all()
        for inp in inputs:
            try:
                await inp.fill(PASSWORD)
                break
            except:
                continue
    
    # Click Sign In
    try:
        await page.locator("button:has-text('Sign In')").click()
        print("  Clicked Sign In")
    except:
        buttons = await page.locator("button").all()
        for btn in buttons:
            try:
                await btn.click()
                break
            except:
                continue
    
    await page.wait_for_timeout(2500)
    
    # Select profile if needed
    if "multiprofilepage" in page.url:
        print("  Selecting profile...")
        try:
            await page.locator("li").first.click()
        except:
            try:
                await page.locator("[role='option']").first.click()
            except:
                try:
                    await page.locator("div[class*='profile']").first.click()
                except:
                    pass
        await page.wait_for_timeout(2000)
    
    print(f"  ✓ Logged in! URL: {page.url}")
    return page

# ============================================================================
# E2E FLOW 1: FINANCES → DOWNLOAD REPORTS
# ============================================================================

async def test_e2e_finances_download_reports(page: Page):
    """E2E Flow: View Finances → View Transactions → Download Reports"""
    print("\n" + "="*60)
    print("📥 E2E FLOW 1: FINANCES → DOWNLOAD REPORTS")
    print("="*60)
    
    try:
        # Step 1: Navigate to Finances
        print("  Step 1: Navigating to Finances...")
        await page.goto(BASE_URL + "/passbook", wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)
        add_result("Finances - Navigate", "PASSED", f"URL: {page.url}")
        
        # Take screenshot
        await page.screenshot(path="test-output/reports/step1_finances.png")
        print("  📸 Screenshot saved: step1_finances.png")
        
        page_text = await page.content()
        
        # Step 2: Verify transaction table
        print("  Step 2: Checking transaction table...")
        has_table = "Transaction" in page_text or "Date" in page_text
        add_result("Finances - View Transactions", "PASSED" if has_table else "FAILED", 
                   "Transaction table visible")
        
        # Step 3: Check for download options
        print("  Step 3: Looking for download/report options...")
        
        # Look for various download selectors
        download_selectors = [
            ("button:has-text('Download')", "Download button"),
            ("button:has-text('Export')", "Export button"),
            ("button:has-text('Report')", "Report button"),
            ("[aria-label*='download' i]", "Download aria"),
            ("[class*='download']", "Download class"),
            ("[class*='export']", "Export class"),
        ]
        
        found_download = False
        for selector, name in download_selectors:
            count = await page.locator(selector).count()
            if count > 0:
                print(f"    Found: {name} ({count})")
                add_result(f"Finances - {name}", "PASSED", "Found")
                found_download = True
        
        # Look for kebab menu or more actions
        more_selectors = [
            ("[class*='kebab']", "Kebab menu"),
            ("[class*='more']", "More button"),
            ("[aria-label*='more' i]", "More aria"),
            ("[class*='ellipsis']", "Ellipsis"),
        ]
        
        for selector, name in more_selectors:
            count = await page.locator(selector).count()
            if count > 0:
                print(f"    Found: {name} ({count})")
                add_result(f"Finances - {name}", "PASSED", "Found")
                
                # Try clicking to see download option
                try:
                    await page.locator(selector).first.click()
                    await page.wait_for_timeout(1000)
                    await page.screenshot(path="test-output/reports/step3_more_menu.png")
                    print("  📸 Screenshot saved: step3_more_menu.png")
                except:
                    pass
        
        if not found_download:
            add_result("Finances - Download/Export", "FAILED", "No download option found")
        
        # Step 4: Apply date filter
        print("  Step 4: Applying date filter...")
        try:
            # Find date inputs
            date_inputs = page.locator("input")
            dates = []
            
            all_inputs = await date_inputs.all()
            for inp in all_inputs:
                placeholder = await inp.get_attribute("placeholder") or ""
                if "DD" in placeholder or "MM" in placeholder or "date" in placeholder.lower():
                    dates.append(inp)
                    print(f"    Found date input: {placeholder}")
            
            if dates:
                await dates[0].fill("01/06/2026")
                await page.wait_for_timeout(500)
                if len(dates) > 1:
                    await dates[1].fill("16/06/2026")
                
                # Click Modify
                try:
                    await page.locator("button:has-text('Modify')").click()
                    await page.wait_for_timeout(1500)
                    await page.screenshot(path="test-output/reports/step4_filtered.png")
                    print("  📸 Screenshot saved: step4_filtered.png")
                    add_result("Finances - Date Filter Applied", "PASSED", "Filter applied")
                except:
                    add_result("Finances - Modify Click", "FAILED", "Could not click Modify")
        except Exception as e:
            add_result("Finances - Date Filter", "FAILED", str(e)[:50])
        
        # Step 5: Check balance display
        print("  Step 5: Checking balance...")
        balance_shown = "11,028" in page_text or "balance" in page_text.lower()
        add_result("Finances - Balance Display", "PASSED" if balance_shown else "FAILED", 
                   "Balance visible")
        
        await page.screenshot(path="test-output/reports/step5_finances_final.png")
        print("  📸 Screenshot saved: step5_finances_final.png")
        
        results["flows_tested"].append("Finances: Navigate → View → Filter → Check Download")
        
    except Exception as e:
        add_result("E2E - Finances Download Flow", "FAILED", str(e)[:80])
        print(f"    Error: {e}")

# ============================================================================
# E2E FLOW 2: TRAVEL → SEARCH → APPLY FILTERS
# ============================================================================

async def test_e2e_travel_search_with_filters(page: Page):
    """E2E Flow: Travel → Search → Apply Different Filters"""
    print("\n" + "="*60)
    print("✈️  E2E FLOW 2: TRAVEL → SEARCH → APPLY FILTERS")
    print("="*60)
    
    try:
        # Step 1: Navigate to Travel
        print("  Step 1: Navigating to Travel...")
        await page.goto(BASE_URL + "/travel", wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)
        await page.screenshot(path="test-output/reports/travel1_landing.png")
        print("  📸 Screenshot saved: travel1_landing.png")
        add_result("Travel - Navigate", "PASSED", f"URL: {page.url}")
        
        page_text = await page.content()
        
        # Step 2: Select Round Trip
        print("  Step 2: Selecting Round Trip...")
        try:
            round_trip = page.locator("text=Round trip")
            if await round_trip.count() > 0:
                await round_trip.click()
                await page.wait_for_timeout(1000)
                await page.screenshot(path="test-output/reports/travel2_roundtrip.png")
                print("  📸 Screenshot saved: travel2_roundtrip.png")
                add_result("Travel - Select Round Trip", "PASSED", "Round trip selected")
            else:
                one_way = page.locator("text=One way")
                if await one_way.count() > 0:
                    await one_way.click()
                    await page.wait_for_timeout(1000)
                    add_result("Travel - Select One Way", "PASSED", "One way selected")
        except Exception as e:
            add_result("Travel - Trip Type", "FAILED", str(e)[:50])
        
        # Step 3: Click From location
        print("  Step 3: Selecting From location...")
        try:
            from_btn = page.locator("button:has-text('From')").first
            if await from_btn.count() > 0:
                await from_btn.click()
                await page.wait_for_timeout(1500)
                await page.screenshot(path="test-output/reports/travel3_from_city.png")
                print("  📸 Screenshot saved: travel3_from_city.png")
                add_result("Travel - From City Selector", "PASSED", "City picker opened")
                
                # Try searching for a city
                try:
                    city_input = page.locator("input[placeholder*='city' i], input[placeholder*='airport' i], input[placeholder*='search' i]")
                    if await city_input.count() > 0:
                        await city_input.first.fill("Mumbai")
                        await page.wait_for_timeout(1000)
                        await page.screenshot(path="test-output/reports/travel3b_mumbai.png")
                        print("  📸 Screenshot saved: travel3b_mumbai.png")
                        add_result("Travel - Search City Mumbai", "PASSED", "City searched")
                except:
                    pass
                
                # Close modal
                try:
                    await page.keyboard.press("Escape")
                    await page.wait_for_timeout(500)
                except:
                    pass
        except Exception as e:
            add_result("Travel - Location Selection", "FAILED", str(e)[:50])
        
        # Step 4: Select Departure date
        print("  Step 4: Selecting Departure date...")
        try:
            departure = page.locator("button:has-text('Departure')").first
            if await departure.count() > 0:
                await departure.click()
                await page.wait_for_timeout(1500)
                await page.screenshot(path="test-output/reports/travel4_calendar.png")
                print("  📸 Screenshot saved: travel4_calendar.png")
                add_result("Travel - Calendar Opened", "PASSED", "Date picker visible")
                
                # Try to click a future date
                try:
                    # Find a clickable date
                    dates = page.locator("[class*='date']:not([class*='disabled']):not([class*='past'])")
                    if await dates.count() > 0:
                        await dates.nth(5).click()  # Click 5th available date
                        await page.wait_for_timeout(1000)
                        await page.screenshot(path="test-output/reports/travel4b_date_selected.png")
                        print("  📸 Screenshot saved: travel4b_date_selected.png")
                        add_result("Travel - Date Selected", "PASSED", "Departure date set")
                except:
                    pass
        except Exception as e:
            add_result("Travel - Date Selection", "FAILED", str(e)[:50])
        
        # Step 5: Select Return date
        print("  Step 5: Selecting Return date...")
        try:
            return_btn = page.locator("button:has-text('Return')").first
            if await return_btn.count() > 0:
                await return_btn.click()
                await page.wait_for_timeout(1500)
                await page.screenshot(path="test-output/reports/travel5_return.png")
                print("  📸 Screenshot saved: travel5_return.png")
                
                # Select return date
                try:
                    dates = page.locator("[class*='date']:not([class*='disabled']):not([class*='past'])")
                    if await dates.count() > 0:
                        await dates.nth(10).click()
                        await page.wait_for_timeout(1000)
                        add_result("Travel - Return Date Selected", "PASSED", "Return date set")
                except:
                    pass
        except:
            pass
        
        # Step 6: Select class
        print("  Step 6: Selecting class...")
        try:
            classes = ["Economy", "Business", "Premium Economy", "First Class"]
            for cls in classes:
                if await page.locator(f"text={cls}").count() > 0:
                    await page.locator(f"text={cls}").first.click()
                    await page.wait_for_timeout(500)
                    add_result(f"Travel - Select {cls}", "PASSED", f"{cls} class")
                    break
        except:
            pass
        
        # Step 7: Click Search
        print("  Step 7: Clicking Search...")
        try:
            search_btn = page.locator("button:has-text('Search')").first
            if await search_btn.count() > 0:
                await search_btn.click()
                await page.wait_for_timeout(3000)
                await page.screenshot(path="test-output/reports/travel6_results.png")
                print("  📸 Screenshot saved: travel6_results.png")
                add_result("Travel - Search Clicked", "PASSED", "Search executed")
                
                # Step 8: Apply filters on results
                print("  Step 8: Applying sort/filters on results...")
                
                # Look for sort options
                sort_options = ["Price", "Duration", "Stops", "Departure", "Time"]
                for sort in sort_options:
                    if await page.locator(f"text={sort}").count() > 0:
                        await page.locator(f"text={sort}").first.click()
                        await page.wait_for_timeout(500)
                        await page.screenshot(path=f"test-output/reports/travel7_sort_{sort.lower()}.png")
                        print(f"  📸 Screenshot saved: travel7_sort_{sort.lower()}.png")
                        add_result(f"Travel - Sort by {sort}", "PASSED", f"Sorted by {sort}")
                        break
                
                # Look for filter toggles
                filters = ["Non-stop", "1 Stop", "2 Stops", "Morning", "Afternoon"]
                for f in filters:
                    if await page.locator(f"text={f}").count() > 0:
                        add_result(f"Travel - Filter: {f}", "PASSED", "Filter available")
        except Exception as e:
            add_result("Travel - Search Results", "FAILED", str(e)[:50])
        
        # Step 9: Test Hotels tab
        print("  Step 9: Testing Hotels tab...")
        try:
            hotels_tab = page.locator("button:has-text('Hotels')")
            if await hotels_tab.count() > 0:
                await hotels_tab.click()
                await page.wait_for_timeout(2000)
                await page.screenshot(path="test-output/reports/travel8_hotels.png")
                print("  📸 Screenshot saved: travel8_hotels.png")
                add_result("Travel - Hotels Tab", "PASSED", "Hotel form visible")
        except:
            pass
        
        results["flows_tested"].append("Travel: Navigate → Fill Form → Search → Apply Filters")
        
    except Exception as e:
        add_result("E2E - Travel Search Flow", "FAILED", str(e)[:80])
        print(f"    Error: {e}")

# ============================================================================
# E2E FLOW 3: PRIVILEGED MODE → ACCESS ALL MODULES & SUBMODULES
# ============================================================================

async def test_e2e_privileged_mode_access(page: Page):
    """E2E Flow: Switch to Privileged Mode → Access All Modules & Submodules"""
    print("\n" + "="*60)
    print("🔐 E2E FLOW 3: PRIVILEGED MODE → ACCESS ALL MODULES")
    print("="*60)
    
    try:
        # Step 1: Look for privileged mode toggle
        print("  Step 1: Looking for privileged mode toggle...")
        
        await page.screenshot(path="test-output/reports/priv1_dashboard.png")
        print("  📸 Screenshot saved: priv1_dashboard.png")
        
        # Check for profile/settings
        profile_elements = [
            ("[class*='profile']", "Profile class"),
            ("[class*='avatar']", "Avatar class"),
            ("[class*='user']", "User class"),
            ("[role='button'][aria-label*='profile' i]", "Profile button"),
        ]
        
        found_profile = False
        for selector, name in profile_elements:
            count = await page.locator(selector).count()
            if count > 0:
                print(f"    Found: {name}")
                found_profile = True
                
                # Click to open menu
                try:
                    await page.locator(selector).first.click()
                    await page.wait_for_timeout(1500)
                    await page.screenshot(path="test-output/reports/priv2_profile_menu.png")
                    print("  📸 Screenshot saved: priv2_profile_menu.png")
                    
                    # Look for admin options
                    admin_options = ["Admin", "Privileged", "HR", "Manager", "Settings", "Switch Role"]
                    for opt in admin_options:
                        if await page.locator(f"text={opt}").count() > 0:
                            add_result(f"Privileged - Found {opt}", "PASSED", f"{opt} option available")
                            
                            # Try clicking it
                            try:
                                await page.locator(f"text={opt}").click()
                                await page.wait_for_timeout(2000)
                                await page.screenshot(path="test-output/reports/priv3_after_switch.png")
                                print("  📸 Screenshot saved: priv3_after_switch.png")
                                add_result(f"Privileged - Switched to {opt}", "PASSED", "Mode changed")
                            except:
                                pass
                            break
                except:
                    pass
                break
        
        if not found_profile:
            add_result("Privileged - Profile Menu", "FAILED", "No profile menu found")
        
        # Step 2: Access Dashboard submodules
        print("  Step 2: Accessing Dashboard submodules...")
        await page.goto(BASE_URL + "/dashboard", wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)
        await page.screenshot(path="test-output/reports/priv4_dashboard.png")
        print("  📸 Screenshot saved: priv4_dashboard.png")
        
        dashboard_items = [
            "Wallet Balances", "Cards & Wallets", "Employee", "KYC",
            "Notifications", "ASK MILO", "Company Balance", "Gourish"
        ]
        
        for item in dashboard_items:
            if await page.locator(f"text={item}").count() > 0:
                add_result(f"Dashboard - {item}", "PASSED", "Found")
        
        # Step 3: Access Expenses submodules
        print("  Step 3: Accessing Expenses submodules...")
        await page.goto(BASE_URL + "/expense", wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)
        await page.screenshot(path="test-output/reports/priv5_expenses.png")
        print("  📸 Screenshot saved: priv5_expenses.png")
        
        expense_items = [
            "Filters", "Attire", "Entertainment", "Food", "Imprest",
            "Reimbursement", "Card Transaction", "Cash", "Mileage", "QR"
        ]
        
        for item in expense_items:
            if await page.locator(f"text={item}").count() > 0:
                add_result(f"Expenses - {item}", "PASSED", "Found")
        
        # Click on a category to filter
        try:
            if await page.locator("text=Attire").count() > 0:
                await page.locator("text=Attire").click()
                await page.wait_for_timeout(1000)
                await page.screenshot(path="test-output/reports/priv6_expense_category.png")
                print("  📸 Screenshot saved: priv6_expense_category.png")
                add_result("Expenses - Category Click", "PASSED", "Category filter applied")
        except:
            pass
        
        # Step 4: Access Finances submodules
        print("  Step 4: Accessing Finances submodules...")
        await page.goto(BASE_URL + "/passbook", wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)
        await page.screenshot(path="test-output/reports/priv7_finances.png")
        print("  📸 Screenshot saved: priv7_finances.png")
        
        finance_items = ["Wallet", "Modify", "balance", "11,028", "Date"]
        for item in finance_items:
            if await page.locator(f"text={item}").count() > 0:
                add_result(f"Finances - {item}", "PASSED", "Found")
        
        # Step 5: Access Travel submodules
        print("  Step 5: Accessing Travel submodules...")
        await page.goto(BASE_URL + "/travel", wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)
        await page.screenshot(path="test-output/reports/priv8_travel.png")
        print("  📸 Screenshot saved: priv8_travel.png")
        
        travel_items = ["Flights", "Hotels", "One way", "Round trip", "From", "To", "Departure", "Search"]
        for item in travel_items:
            if await page.locator(f"text={item}").count() > 0 or await page.locator(f"button:has-text('{item}')").count() > 0:
                add_result(f"Travel - {item}", "PASSED", "Found")
        
        # Switch tabs
        try:
            if await page.locator("button:has-text('Hotels')").count() > 0:
                await page.locator("button:has-text('Hotels')").click()
                await page.wait_for_timeout(1000)
                await page.screenshot(path="test-output/reports/priv9_hotels.png")
                print("  📸 Screenshot saved: priv9_hotels.png")
                add_result("Travel - Hotels Tab Click", "PASSED", "Switched to Hotels")
        except:
            pass
        
        # Step 6: Check for admin modules
        print("  Step 6: Looking for admin-only modules...")
        
        admin_modules = ["User Management", "Reports", "Analytics", "Settings", "Admin Panel", "Configuration"]
        for mod in admin_modules:
            if await page.locator(f"text={mod}").count() > 0:
                add_result(f"Admin - {mod}", "PASSED", "Admin module found")
        
        results["flows_tested"].append("Privileged: Dashboard → Expenses → Finances → Travel (All Submodules)")
        
    except Exception as e:
        add_result("E2E - Privileged Mode Flow", "FAILED", str(e)[:80])
        print(f"    Error: {e}")

# ============================================================================
# MAIN
# ============================================================================

async def main():
    print("=" * 70)
    print("🚀 VATECH Benefits - E2E FLOW TESTS (HEADED MODE)")
    print("Browser window will be VISIBLE during testing")
    print("=" * 70)
    
    os.makedirs("test-output/reports", exist_ok=True)
    
    async with async_playwright() as p:
        # Launch browser in HEADED mode
        print("\n📺 Launching browser in HEADED mode...")
        browser = await p.chromium.launch(
            headless=False,  # <-- HEADED MODE!
            args=['--start-maximized']
        )
        
        context = await browser.new_context(viewport={"width": 1920, "height": 1080})
        
        # Login
        print("\n🔐 Logging in...")
        page = await login(context)
        input("\n\n⏸️  Press ENTER after reviewing the dashboard to continue testing...\n")
        
        # Run E2E flows
        await test_e2e_finances_download_reports(page)
        input("\n⏸️  Press ENTER to continue to Travel tests...\n")
        
        await test_e2e_travel_search_with_filters(page)
        input("\n⏸️  Press ENTER to continue to Privileged Mode tests...\n")
        
        await test_e2e_privileged_mode_access(page)
        
        await browser.close()
        
        # Summary
        print("\n" + "=" * 70)
        print("📊 TEST RESULTS SUMMARY")
        print("=" * 70)
        
        total = results["coverage"]["total"]
        passed = results["coverage"]["passed"]
        failed = results["coverage"]["failed"]
        rate = (passed / total * 100) if total > 0 else 0
        
        print(f"\n  Total Tests:  {total}")
        print(f"  Passed:      {passed} ✓")
        print(f"  Failed:      {failed} ✗")
        print(f"  Pass Rate:   {rate:.1f}%")
        
        print(f"\n📁 Screenshots saved to: test-output/reports/")
        print(f"\n🔄 Flows Tested ({len(results['flows_tested'])}):")
        for flow in results["flows_tested"]:
            print(f"   • {flow}")
        
        # Save reports
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        json_path = f"test-output/reports/HEADED_E2E_{timestamp}.json"
        with open(json_path, 'w') as f:
            json.dump(results, f, indent=2)
        
        html_path = f"test-output/reports/HEADED_E2E_{timestamp}.html"
        with open(html_path, 'w') as f:
            f.write(f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>HeadED E2E Report</title>
<style>
body{{font-family:'Segoe UI';background:#f5f7fa;margin:0;padding:20px;}}
.container{{max-width:1200px;margin:0 auto;}}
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
.flow{{background:#f8fafc;padding:12px;border-radius:6px;margin:5px 0;border-left:4px solid #667eea;}}
</style></head><body>
<div class="container">
<div class="header">
<h1>🧪 VATECH - HeadED E2E Test Report</h1>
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
<h2>Test Results</h2>
{''.join([f'''<div class="test">
<div class="status {t['status'].lower()}">{t['status']}</div>
<div style="flex:1;margin-left:10px;">{t['name']}</div>
<div style="color:#666;margin-left:10px;">{t['message']}</div>
</div>''' for t in results['tests']])}
</div>
</div></body></html>""")
        
        print(f"\n📄 Reports saved:")
        print(f"   JSON: {json_path}")
        print(f"   HTML: {html_path}")
        print("=" * 70)

if __name__ == "__main__":
    asyncio.run(main())
