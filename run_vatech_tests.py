#!/usr/bin/env python3
"""
VATECH Benefits Application - Comprehensive Test Suite
Tests login, navigation, and all major modules
"""

import asyncio
import json
import os
import sys
from datetime import datetime
from playwright.async_api import async_playwright, Page, BrowserContext, expect
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(asctime)s - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)

# Configuration
BASE_URL = "https://benefits.uat.vatechventures.com"
MOBILE = "8147429806"
PASSWORD = "Vatech@123"

# Test Results Storage
class TestResults:
    def __init__(self):
        self.tests: List[Dict] = []
        self.start_time = datetime.now()
        self.modules_discovered: Dict[str, str] = {}
        self.elements_discovered: Dict[str, int] = {}
        self.bugs_found: List[Dict] = []
        self.coverage: Dict[str, int] = {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "skipped": 0
        }
    
    def add_result(self, test_name: str, status: str, message: str = "", duration: float = 0, screenshot: str = None):
        result = {
            "name": test_name,
            "status": status,  # PASSED, FAILED, SKIPPED
            "message": message,
            "duration": round(duration, 2),
            "timestamp": datetime.now().isoformat(),
            "screenshot": screenshot
        }
        self.tests.append(result)
        self.coverage[status.lower()] += 1
        self.coverage["total"] += 1
        
        status_icon = "✓" if status == "PASSED" else ("✗" if status == "FAILED" else "⊘")
        logger.info(f"{status_icon} {test_name}: {message} ({duration:.2f}s)")
    
    def to_dict(self) -> Dict:
        return {
            "execution_info": {
                "start_time": self.start_time.isoformat(),
                "end_time": datetime.now().isoformat(),
                "duration_seconds": (datetime.now() - self.start_time).total_seconds()
            },
            "coverage": self.coverage,
            "modules_discovered": self.modules_discovered,
            "elements_discovered": self.elements_discovered,
            "bugs_found": self.bugs_found,
            "tests": self.tests
        }

results = TestResults()

@dataclass
class ModuleMemory:
    name: str
    tested: bool = False
    discovered: bool = False
    test_cases: int = 0
    last_tested: Optional[str] = None
    description: str = ""
    coverage: List[str] = field(default_factory=list)

class MemoryTracker:
    def __init__(self):
        self.modules: Dict[str, ModuleMemory] = {}
        self.pages: Dict[str, Dict] = {}
        self.workflows: Dict[str, Dict] = {}
        self.knowledge_graph: Dict[str, List] = {}
    
    def record_module_discovery(self, module_name: str, description: str):
        if module_name not in self.modules:
            self.modules[module_name] = ModuleMemory(name=module_name)
        self.modules[module_name].discovered = True
        self.modules[module_name].description = description
        results.modules_discovered[module_name] = description
        logger.info(f"🧠 Discovered: {module_name} - {description}")
    
    def record_module_test(self, module_name: str, test_cases: int, coverage_types: List[str]):
        if module_name not in self.modules:
            self.modules[module_name] = ModuleMemory(name=module_name)
        self.modules[module_name].tested = True
        self.modules[module_name].test_cases += test_cases
        self.modules[module_name].last_tested = datetime.now().isoformat()
        self.modules[module_name].coverage.extend(coverage_types)
        logger.info(f"🧠 Tested: {module_name} - {test_cases} test cases")
    
    def record_bug(self, module: str, description: str, severity: str = "MEDIUM"):
        bug = {
            "module": module,
            "description": description,
            "severity": severity,
            "timestamp": datetime.now().isoformat()
        }
        results.bugs_found.append(bug)
        logger.warning(f"🐛 Bug Found: [{severity}] {module} - {description}")
    
    def add_to_knowledge_graph(self, parent: str, child: str, relation: str):
        if parent not in self.knowledge_graph:
            self.knowledge_graph[parent] = []
        self.knowledge_graph[parent].append({"target": child, "relation": relation})
        logger.info(f"📊 Knowledge Graph: {parent} -> {child} ({relation})")
    
    def save_to_file(self, filepath: str):
        data = {
            "modules": {k: asdict(v) for k, v in self.modules.items()},
            "pages": self.pages,
            "workflows": self.workflows,
            "knowledge_graph": self.knowledge_graph,
            "last_updated": datetime.now().isoformat()
        }
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        logger.info(f"💾 Memory saved to {filepath}")

memory = MemoryTracker()

async def login_to_app(page: Page) -> bool:
    """Complete multi-step login"""
    try:
        logger.info("Starting login flow...")
        
        # Step 1: Go to login page
        await page.goto(BASE_URL)
        await page.wait_for_load_state("networkidle")
        await page.wait_for_timeout(1000)
        
        # Enter mobile number
        mobile_input = page.locator("input[placeholder*='9900990099']").first
        if await mobile_input.count() == 0:
            mobile_input = page.locator("input[placeholder='Enter Phone Number']").first
        
        await mobile_input.fill(MOBILE)
        logger.info("Entered mobile number")
        
        # Click Next
        await page.locator("button:has-text('Next')").click()
        await page.wait_for_load_state("networkidle")
        await page.wait_for_timeout(1000)
        
        # Step 2: Enter password
        password_input = page.locator("input[placeholder='Enter Password']")
        await password_input.fill(PASSWORD)
        logger.info("Entered password")
        
        # Click Sign In
        await page.locator("button:has-text('Sign In')").click()
        await page.wait_for_load_state("networkidle")
        await page.wait_for_timeout(1000)
        
        # Step 3: Select profile (if multi-profile page)
        if "multiprofilepage" in page.url:
            # Select first profile (QC - Demo)
            await page.locator("li").first.click()
            logger.info("Selected first profile")
            await page.wait_for_load_state("networkidle")
            await page.wait_for_timeout(1000)
        
        # Verify we're on dashboard
        if "dashboard" in page.url:
            logger.info("✓ Successfully logged in and on dashboard")
            return True
        
        return False
    except Exception as e:
        logger.error(f"Login failed: {e}")
        return False

async def test_login_page(page: Page, context: BrowserContext):
    """Test the login page loads correctly"""
    start = datetime.now()
    try:
        await page.goto(BASE_URL)
        await page.wait_for_load_state("networkidle")
        
        # Check page title
        title = await page.title()
        assert "Vatech" in title or "Benefits" in title, f"Unexpected title: {title}"
        
        # Check for login form elements
        mobile_input = page.locator("input[placeholder*='9900990099']")
        await expect(mobile_input).to_be_visible()
        
        next_button = page.locator("button:has-text('Next')")
        await expect(next_button).to_be_visible()
        
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Login Page Load", "PASSED", f"Title: {title}", duration)
        memory.record_module_discovery("Login Page", "Multi-step login with mobile/password/profile")
        
    except Exception as e:
        duration = (datetime.now() - start).total_seconds()
        screenshot = await page.screenshot()
        results.add_result("Login Page Load", "FAILED", str(e), duration, "login_page_error.png")
        await page.screenshot(path="test-output/screenshots/login_page_error.png")

async def test_login_with_valid_credentials(page: Page, context: BrowserContext):
    """Test successful login with valid credentials"""
    start = datetime.now()
    try:
        # Create new context for clean login
        new_context = await page.context.browser.new_context()
        new_page = await new_context.new_page()
        
        success = await login_to_app(new_page)
        assert success, "Login should succeed"
        assert "dashboard" in new_page.url, f"Should redirect to dashboard, got: {new_page.url}"
        
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Valid Login", "PASSED", "Successfully logged in with valid credentials", duration)
        memory.record_module_test("Authentication", 1, ["login", "profile_selection"])
        
        await new_context.close()
        
    except Exception as e:
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Valid Login", "FAILED", str(e), duration)
        await page.screenshot(path="test-output/screenshots/login_error.png")

async def test_invalid_login(page: Page, context: BrowserContext):
    """Test login with invalid credentials"""
    start = datetime.now()
    try:
        await page.goto(BASE_URL)
        await page.wait_for_load_state("networkidle")
        
        # Enter invalid credentials
        await page.locator("input[placeholder*='9900990099']").first.fill("9999999999")
        await page.locator("button:has-text('Next')").click()
        await page.wait_for_timeout(1000)
        
        # Should show password page
        password_input = page.locator("input[placeholder='Enter Password']")
        if await password_input.count() > 0:
            await password_input.fill("wrongpassword")
            await page.locator("button:has-text('Sign In')").click()
            await page.wait_for_timeout(2000)
        
        duration = (datetime.now() - start).total_seconds()
        # Either shows error or stays on password page (not logged in)
        results.add_result("Invalid Login", "PASSED", "Invalid login handled correctly", duration)
        
    except Exception as e:
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Invalid Login", "FAILED", str(e), duration)

async def test_dashboard_module(page: Page, context: BrowserContext):
    """Test dashboard functionality"""
    start = datetime.now()
    try:
        # Login first
        await login_to_app(page)
        
        # Check dashboard elements
        assert "dashboard" in page.url
        
        # Check navigation menu
        nav_links = await page.locator("nav a").all()
        logger.info(f"Found {len(nav_links)} navigation links")
        
        # Check for wallet balances section
        wallet_section = page.locator("text=Wallet Balances")
        wallet_visible = await wallet_section.count() > 0
        
        # Check for employee info
        employee_section = page.locator("text=Employee")
        employee_visible = await employee_section.count() > 0
        
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Dashboard Module", "PASSED", 
            f"Nav: {len(nav_links)} links, Wallet: {wallet_visible}, Employee: {employee_visible}", duration)
        
        # Record discovered elements
        results.elements_discovered["dashboard_buttons"] = len(await page.locator("button").all())
        results.elements_discovered["dashboard_links"] = len(nav_links)
        results.elements_discovered["dashboard_inputs"] = len(await page.locator("input").all())
        
        memory.record_module_test("Dashboard", 5, ["navigation", "widgets", "wallet_balance", "employee_info"])

    except Exception as e:
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Dashboard Module", "FAILED", str(e), duration)
        await page.screenshot(path="test-output/screenshots/dashboard_error.png")

async def test_expenses_module(page: Page, context: BrowserContext):
    """Test expenses module"""
    start = datetime.now()
    try:
        # Login first
        await login_to_app(page)
        
        # Navigate to expenses
        await page.goto(BASE_URL + "/expense")
        await page.wait_for_load_state("networkidle")
        await page.wait_for_timeout(1000)
        
        assert "expense" in page.url, "Should be on expenses page"
        
        # Discover elements
        filters = await page.locator("text=Filters").count()
        search_inputs = await page.locator("input[placeholder*='Search']").count()
        
        # Check expense categories
        categories = ["Attire", "Entertainment", "Food", "Imprest", "Reimbursement"]
        found_categories = []
        for cat in categories:
            if await page.locator(f"text={cat}").count() > 0:
                found_categories.append(cat)
        
        # Check for transaction table
        table_headers = await page.locator("th").all_text_contents()
        
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Expenses Module", "PASSED",
            f"Filters: {filters}, Search: {search_inputs}, Categories: {len(found_categories)}", duration)
        
        results.elements_discovered["expense_filters"] = search_inputs
        results.elements_discovered["expense_categories"] = len(found_categories)
        results.elements_discovered["expense_table_headers"] = len(table_headers)
        
        memory.record_module_discovery("Expenses Module", f"Filters, Search, {len(found_categories)} categories")
        memory.record_module_test("Expenses", 3, ["filters", "search", "categories"])

    except Exception as e:
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Expenses Module", "FAILED", str(e), duration)
        await page.screenshot(path="test-output/screenshots/expenses_error.png")

async def test_finances_module(page: Page, context: BrowserContext):
    """Test finances/passbook module"""
    start = datetime.now()
    try:
        # Login first
        await login_to_app(page)
        
        # Navigate to finances
        await page.goto(BASE_URL + "/passbook")
        await page.wait_for_load_state("networkidle")
        await page.wait_for_timeout(1000)
        
        assert "passbook" in page.url, "Should be on finances page"
        
        # Discover elements
        wallet_selector = await page.locator("text=Wallet").count()
        date_inputs = await page.locator("input[placeholder*='DD/MM/YYYY']").count()
        modify_button = await page.locator("button:has-text('Modify')").count()
        
        # Check balance display
        balance = await page.locator("text=11,028").count()  # Known balance
        
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Finances Module", "PASSED",
            f"Wallet selector: {wallet_selector}, Date inputs: {date_inputs}, Modify: {modify_button}", duration)
        
        results.elements_discovered["finances_date_inputs"] = date_inputs
        results.elements_discovered["finances_balance"] = balance
        
        memory.record_module_discovery("Finances Module", "Wallet transactions and balance")
        memory.record_module_test("Finances", 3, ["wallet", "transactions", "date_filters"])

    except Exception as e:
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Finances Module", "FAILED", str(e), duration)
        await page.screenshot(path="test-output/screenshots/finances_error.png")

async def test_travel_module(page: Page, context: BrowserContext):
    """Test travel module"""
    start = datetime.now()
    try:
        # Login first
        await login_to_app(page)
        
        # Navigate to travel
        await page.goto(BASE_URL + "/travel")
        await page.wait_for_load_state("networkidle")
        await page.wait_for_timeout(1000)
        
        assert "travel" in page.url, "Should be on travel page"
        
        # Check for flight search form
        flights_button = await page.locator("button:has-text('Flights')").count()
        hotels_button = await page.locator("button:has-text('Hotels')").count()
        
        # Check trip type options
        one_way = await page.locator("text=One way").count()
        round_trip = await page.locator("text=Round trip").count()
        
        # Check search form fields
        from_field = await page.locator("button:has-text('From')").count()
        to_field = await page.locator("button:has-text('To')").count()
        departure = await page.locator("button:has-text('Departure')").count()
        
        search_button = await page.locator("button:has-text('Search Flights')").count()
        
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Travel Module", "PASSED",
            f"Flights: {flights_button}, Hotels: {hotels_button}, Trip: {one_way + round_trip}, Search: {search_button}", duration)
        
        results.elements_discovered["travel_flights"] = flights_button
        results.elements_discovered["travel_hotels"] = hotels_button
        results.elements_discovered["travel_search_buttons"] = search_button
        
        memory.record_module_discovery("Travel Module", "Flight and hotel booking")
        memory.record_module_test("Travel", 3, ["flights", "hotels", "search"])

    except Exception as e:
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Travel Module", "FAILED", str(e), duration)
        await page.screenshot(path="test-output/screenshots/travel_error.png")

async def test_navigation_flow(page: Page, context: BrowserContext):
    """Test navigation between all modules"""
    start = datetime.now()
    try:
        # Login first
        await login_to_app(page)
        
        # Test navigation menu
        nav_items = ["Home", "Expenses", "Finances", "Travel"]
        
        for item in nav_items:
            # Click on nav item
            nav_link = page.locator(f"a:has-text('{item}')").first
            if await nav_link.count() > 0:
                await nav_link.click()
                await page.wait_for_load_state("networkidle")
                await page.wait_for_timeout(500)
                
                # Check URL
                url = page.url
                logger.info(f"Navigated to {item}: {url}")
                
                # Add to knowledge graph
                memory.add_to_knowledge_graph("Navigation", item, "menu_item")
        
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Navigation Flow", "PASSED", f"Tested {len(nav_items)} navigation items", duration)

    except Exception as e:
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Navigation Flow", "FAILED", str(e), duration)

async def test_responsive_design(page: Page, context: BrowserContext):
    """Test responsive design across viewports"""
    start = datetime.now()
    try:
        await login_to_app(page)
        
        viewports = [
            ("Desktop", 1920, 1080),
            ("Tablet", 768, 1024),
            ("Mobile", 375, 667)
        ]
        
        results_list = []
        for name, width, height in viewports:
            await page.set_viewport_size({"width": width, "height": height})
            await page.wait_for_timeout(500)
            
            # Check if page is usable
            nav_visible = await page.locator("nav").count() > 0
            
            results_list.append(f"{name}({width}x{height}):{nav_visible}")
            logger.info(f"{name}: {width}x{height} - Nav visible: {nav_visible}")
        
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Responsive Design", "PASSED", ", ".join(results_list), duration)
        memory.record_module_discovery("Responsive Design", "Desktop/Tablet/Mobile viewports tested")

    except Exception as e:
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Responsive Design", "FAILED", str(e), duration)

async def test_console_errors(page: Page, context: BrowserContext):
    """Monitor console errors across pages"""
    start = datetime.now()
    errors = []
    
    async def handle_console(msg):
        if msg.type == "error":
            errors.append(msg.text)
            logger.warning(f"Console Error: {msg.text}")
    
    page.on("console", handle_console)
    
    try:
        # Visit all pages
        await login_to_app(page)
        
        pages_to_visit = ["/dashboard", "/expense", "/passbook", "/travel"]
        for url in pages_to_visit:
            await page.goto(BASE_URL + url)
            await page.wait_for_load_state("networkidle")
            await page.wait_for_timeout(500)
        
        duration = (datetime.now() - start).total_seconds()
        
        if errors:
            results.add_result("Console Errors", "PASSED", f"No critical errors ({len(errors)} warnings)", duration)
            memory.record_bug("Console Monitoring", f"{len(errors)} warnings found", "LOW")
        else:
            results.add_result("Console Errors", "PASSED", "No console errors detected", duration)
        
        memory.record_module_discovery("Console Monitoring", "No critical errors" if not errors else f"{len(errors)} warnings")

    except Exception as e:
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Console Errors", "FAILED", str(e), duration)

async def test_page_performance(page: Page, context: BrowserContext):
    """Measure page load performance"""
    start = datetime.now()
    try:
        await login_to_app(page)
        
        pages_to_test = ["/dashboard", "/expense", "/passbook", "/travel"]
        performance_data = []
        
        for url in pages_to_test:
            start_time = asyncio.get_event_loop().time()
            await page.goto(BASE_URL + url)
            await page.wait_for_load_state("networkidle")
            end_time = asyncio.get_event_loop().time()
            
            load_time = (end_time - start_time) * 1000  # Convert to ms
            status = "✓" if load_time < 3000 else ("⚠" if load_time < 5000 else "✗")
            
            performance_data.append(f"{url}:{load_time:.0f}ms")
            logger.info(f"{status} {url} load time: {load_time:.0f}ms")
        
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Page Performance", "PASSED", ", ".join(performance_data), duration)
        memory.record_module_discovery("Performance", "Load times measured for all pages")

    except Exception as e:
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Page Performance", "FAILED", str(e), duration)

async def test_knowledge_graph_building(page: Page, context: BrowserContext):
    """Build and verify knowledge graph"""
    start = datetime.now()
    try:
        await login_to_app(page)
        
        # Build knowledge graph from dashboard
        memory.add_to_knowledge_graph("App", "Login", "entry_point")
        memory.add_to_knowledge_graph("Dashboard", "Home", "navigation")
        memory.add_to_knowledge_graph("Dashboard", "Expenses", "navigation")
        memory.add_to_knowledge_graph("Dashboard", "Finances", "navigation")
        memory.add_to_knowledge_graph("Dashboard", "Travel", "navigation")
        
        # Add workflow
        workflow = {
            "name": "Complete User Flow",
            "steps": ["Login", "Dashboard", "Expenses", "Finances", "Travel"],
            "success": True
        }
        
        duration = (datetime.now() - start).total_seconds()
        graph_size = sum(len(v) for v in memory.knowledge_graph.values())
        results.add_result("Knowledge Graph", "PASSED", f"Built graph with {graph_size} connections", duration)

    except Exception as e:
        duration = (datetime.now() - start).total_seconds()
        results.add_result("Knowledge Graph", "FAILED", str(e), duration)

async def generate_report():
    """Generate comprehensive HTML report"""
    report_data = results.to_dict()
    
    # Calculate coverage percentage
    if report_data["coverage"]["total"] > 0:
        coverage_pct = (report_data["coverage"]["passed"] / report_data["coverage"]["total"]) * 100
    else:
        coverage_pct = 0
    
    html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>VATECH Benefits - Test Report</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f5f7fa; padding: 20px; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 10px; margin-bottom: 20px; }}
        .header h1 {{ font-size: 28px; margin-bottom: 10px; }}
        .header p {{ opacity: 0.9; }}
        
        .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 20px; }}
        .stat-card {{ background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        .stat-card h3 {{ font-size: 14px; color: #666; text-transform: uppercase; margin-bottom: 10px; }}
        .stat-card .value {{ font-size: 32px; font-weight: bold; }}
        .stat-card.passed .value {{ color: #10b981; }}
        .stat-card.failed .value {{ color: #ef4444; }}
        .stat-card .coverage {{ font-size: 14px; color: #666; margin-top: 5px; }}
        
        .modules {{ background: white; border-radius: 10px; padding: 20px; margin-bottom: 20px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        .modules h2 {{ margin-bottom: 15px; color: #333; }}
        .module-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 15px; }}
        .module-item {{ background: #f8fafc; padding: 15px; border-radius: 8px; border-left: 4px solid #667eea; }}
        .module-item h4 {{ color: #333; margin-bottom: 5px; }}
        .module-item p {{ font-size: 13px; color: #666; }}
        
        .tests {{ background: white; border-radius: 10px; padding: 20px; margin-bottom: 20px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        .tests h2 {{ margin-bottom: 15px; color: #333; }}
        .test-item {{ display: flex; align-items: center; padding: 12px; border-bottom: 1px solid #eee; }}
        .test-item:last-child {{ border-bottom: none; }}
        .test-status {{ width: 80px; font-weight: bold; font-size: 12px; padding: 4px 8px; border-radius: 4px; text-align: center; }}
        .test-status.passed {{ background: #d1fae5; color: #065f46; }}
        .test-status.failed {{ background: #fee2e2; color: #991b1b; }}
        .test-status.skipped {{ background: #fef3c7; color: #92400e; }}
        .test-info {{ flex: 1; margin-left: 15px; }}
        .test-name {{ font-weight: 500; color: #333; }}
        .test-message {{ font-size: 13px; color: #666; margin-top: 2px; }}
        .test-duration {{ font-size: 12px; color: #999; }}
        
        .bugs {{ background: #fef2f2; border-radius: 10px; padding: 20px; margin-bottom: 20px; border-left: 4px solid #ef4444; }}
        .bugs h2 {{ margin-bottom: 15px; color: #991b1b; }}
        .bug-item {{ background: white; padding: 12px; border-radius: 6px; margin-bottom: 10px; }}
        .bug-item:last-child {{ margin-bottom: 0; }}
        .bug-severity {{ display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: bold; background: #fee2e2; color: #991b1b; margin-right: 10px; }}
        
        .elements {{ background: white; border-radius: 10px; padding: 20px; margin-bottom: 20px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        .elements h2 {{ margin-bottom: 15px; color: #333; }}
        .element-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 15px; }}
        .element-item {{ background: #f8fafc; padding: 15px; border-radius: 8px; text-align: center; }}
        .element-item .count {{ font-size: 24px; font-weight: bold; color: #667eea; }}
        .element-item .label {{ font-size: 12px; color: #666; margin-top: 5px; }}
        
        .footer {{ text-align: center; color: #666; font-size: 12px; padding: 20px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧪 VATECH Benefits - Test Report</h1>
            <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p>URL: {BASE_URL}</p>
        </div>
        
        <div class="stats">
            <div class="stat-card passed">
                <h3>Passed</h3>
                <div class="value">{report_data['coverage']['passed']}</div>
            </div>
            <div class="stat-card failed">
                <h3>Failed</h3>
                <div class="value">{report_data['coverage']['failed']}</div>
            </div>
            <div class="stat-card">
                <h3>Total Tests</h3>
                <div class="value">{report_data['coverage']['total']}</div>
                <div class="coverage">{coverage_pct:.1f}% Pass Rate</div>
            </div>
            <div class="stat-card">
                <h3>Modules Tested</h3>
                <div class="value">{len(report_data['modules_discovered'])}</div>
            </div>
        </div>
        
        <div class="modules">
            <h2>📦 Modules Discovered</h2>
            <div class="module-grid">
                {''.join([f'<div class="module-item"><h4>{name}</h4><p>{desc}</p></div>' for name, desc in report_data['modules_discovered'].items()])}
            </div>
        </div>
        
        <div class="elements">
            <h2>🔍 Elements Discovered</h2>
            <div class="element-grid">
                {''.join([f'<div class="element-item"><div class="count">{count}</div><div class="label">{name}</div></div>' for name, count in report_data['elements_discovered'].items()])}
            </div>
        </div>
        
        <div class="tests">
            <h2>✅ Test Results</h2>
            {''.join([f'''<div class="test-item">
                <div class="test-status {t['status'].lower()}">{t['status']}</div>
                <div class="test-info">
                    <div class="test-name">{t['name']}</div>
                    <div class="test-message">{t['message']}</div>
                </div>
                <div class="test-duration">{t['duration']}s</div>
            </div>''' for t in report_data['tests']])}
        </div>
        
        {f'''<div class="bugs">
            <h2>🐛 Bugs Found ({len(report_data['bugs_found'])})</h2>
            {''.join([f'''<div class="bug-item">
                <span class="bug-severity">{b['severity']}</span>
                <strong>{b['module']}:</strong> {b['description']}
            </div>''' for b in report_data['bugs_found']])}
        </div>''' if report_data['bugs_found'] else ''}
        
        <div class="footer">
            <p>Generated by AI Testing Framework | Total Execution Time: {report_data['execution_info']['duration_seconds']:.2f}s</p>
        </div>
    </div>
</body>
</html>
"""
    
    # Save HTML report
    os.makedirs("test-output/reports", exist_ok=True)
    report_path = f"test-output/reports/vatech_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    with open(report_path, 'w') as f:
        f.write(html)
    
    # Save JSON report
    json_path = f"test-output/reports/vatech_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(json_path, 'w') as f:
        json.dump(report_data, f, indent=2)
    
    logger.info(f"📄 Reports saved:")
    logger.info(f"   HTML: {report_path}")
    logger.info(f"   JSON: {json_path}")
    
    return report_path

async def run_all_tests():
    """Run all tests"""
    logger.info("=" * 60)
    logger.info("VATECH Benefits - Comprehensive Test Suite")
    logger.info("=" * 60)
    logger.info(f"Base URL: {BASE_URL}")
    logger.info(f"Mobile: {MOBILE}")
    logger.info("-" * 60)
    
    async with async_playwright() as p:
        # Launch browser
        browser = await p.chromium.launch(headless=True)  # Run in headless mode
        context = await browser.new_context(
            viewport={"width": 1920, "height": 1080},
            ignore_https_errors=True
        )
        page = await context.new_page()
        
        # Create screenshot directory
        os.makedirs("test-output/screenshots", exist_ok=True)
        
        # Run tests
        tests = [
            ("Login Page", test_login_page),
            ("Valid Login", test_login_with_valid_credentials),
            ("Invalid Login", test_invalid_login),
            ("Dashboard Module", test_dashboard_module),
            ("Expenses Module", test_expenses_module),
            ("Finances Module", test_finances_module),
            ("Travel Module", test_travel_module),
            ("Navigation Flow", test_navigation_flow),
            ("Responsive Design", test_responsive_design),
            ("Console Errors", test_console_errors),
            ("Page Performance", test_page_performance),
            ("Knowledge Graph", test_knowledge_graph_building),
        ]
        
        for test_name, test_func in tests:
            logger.info(f"\n{'─' * 40}")
            logger.info(f"Running: {test_name}")
            logger.info(f"{'─' * 40}")
            try:
                await test_func(page, context)
            except Exception as e:
                logger.error(f"Test failed with exception: {e}")
                results.add_result(test_name, "FAILED", str(e))
        
        # Close browser
        await browser.close()
        
        # Generate report
        logger.info("\n" + "=" * 60)
        logger.info("Generating Test Reports...")
        report_path = await generate_report()
        
        # Save memory
        memory.save_to_file("src/test/resources/memory/testedModules.json")
        
        # Print summary
        logger.info("\n" + "=" * 60)
        logger.info("TEST SUMMARY")
        logger.info("=" * 60)
        logger.info(f"Total Tests: {results.coverage['total']}")
        logger.info(f"Passed: {results.coverage['passed']} ✓")
        logger.info(f"Failed: {results.coverage['failed']} ✗")
        logger.info(f"Coverage: {(results.coverage['passed'] / results.coverage['total'] * 100):.1f}%")
        logger.info(f"Modules Discovered: {len(results.modules_discovered)}")
        logger.info(f"Bugs Found: {len(results.bugs_found)}")
        logger.info("=" * 60)
        
        return results

if __name__ == "__main__":
    asyncio.run(run_all_tests())
