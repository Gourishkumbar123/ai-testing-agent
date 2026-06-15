# 🤖 AI-Powered Playwright E2E Testing Framework (Java)

A production-ready, intelligent Playwright automation framework built with Java that combines traditional end-to-end testing with AI-driven exploration, application memory, coverage intelligence, and autonomous test generation.

## ✨ Features

### 🔐 Authentication & Security Testing
- Valid and invalid login scenarios
- Session persistence validation
- Token and cookie verification
- Role-based access testing
- Logout and session timeout validation
- XSS and SQL injection prevention checks
- Boundary value and negative testing

### 🧠 Intelligent Application Memory
- Maintains a persistent knowledge base of the application
- Tracks visited pages, tested modules, and workflows
- Prevents duplicate exploratory testing
- Learns from previous executions
- Stores discovered defects and observations
- Identifies untested areas automatically

### 🕸️ Application Knowledge Graph
Automatically builds a map of application pages and workflows, tracks relationships between modules and user journeys, understands navigation paths and dependencies, and creates a reusable application model for future test runs.

**Example:**
```
Dashboard
├── Users
│   ├── Create User
│   ├── Edit User
│   └── Delete User
├── Reports
└── Settings
```

### 🔎 AI-Driven Exploratory Testing
- Discovers interactive elements automatically
- Explores forms, tables, buttons, links, and menus
- Generates exploratory scenarios dynamically
- Identifies hidden or untested workflows
- Expands coverage without manual intervention

### 📊 Coverage Intelligence Engine
- Tracks page-level coverage
- Tracks workflow-level coverage
- Identifies partially tested functionality
- Highlights completely untested areas
- Provides risk-based testing recommendations

**Sample Insights:**
- Settings module discovered but never tested
- Role Management workflow partially covered
- Bulk Import feature untested

### 🔄 Self-Healing Locator Engine
- Automatically recovers from locator changes
- Uses fallback strategies:
  - Text matching
  - ARIA labels
  - DOM similarity
  - Nearby element context
- Reduces maintenance caused by UI changes
- Improves long-term test stability

### 🐞 Historical Bug Intelligence
- Maintains a repository of discovered defects
- Associates bugs with pages, workflows, and components
- Automatically prioritizes previously affected areas
- Performs regression validation on historical failures
- Learns from recurring failure patterns

### 🤖 AI Test Generation
- Generates Playwright test cases from discovered workflows
- Produces positive, negative, and boundary scenarios
- Converts exploratory findings into reusable automated tests
- Continuously expands regression coverage

### 🔍 AI Failure Analysis
Captures screenshots, logs, and network activity, uses AI to identify probable root causes, and provides actionable debugging insights.

**Example:**
```
Failure:
Timeout waiting for Login button

AI Analysis:
- Login API returned HTTP 500
- Button never became visible
- Possible backend authentication service issue
```

### 📝 Smart Reporting
- Test execution summary
- Coverage analysis
- Exploratory testing findings
- Bug reports with evidence
- AI-generated root cause suggestions
- Recommendations for future testing

### 🚀 CI/CD Integration
- Jenkins integration
- GitHub Actions support
- GitLab CI support
- Bitbucket Pipelines support
- Automated PR validation
- AI-assisted review comments

## 🏗️ Architecture

```
Playwright
↓
Page Discovery Engine
↓
Application Memory
↓
Knowledge Graph
↓
Coverage Intelligence
↓
AI Explorer
↓
Test Generator
↓
Failure Analyzer
↓
Report Generator
```

## 🎯 Vision

Move beyond predefined automation scripts and create an autonomous QA engineer that can:

1. Discover application functionality
2. Learn workflows automatically
3. Build long-term application memory
4. Identify coverage gaps
5. Generate and execute tests
6. Learn from historical defects
7. Explain failures intelligently
8. Improve testing effectiveness over time

The goal is not just test automation, but continuous application understanding and intelligent quality assurance.

## 📁 Project Structure

```
playwright-ai-testing/
├── src/
│   ├── main/java/com/qa/
│   │   ├── config/
│   │   │   └── TestConfig.java          # Central configuration
│   │   ├── pages/
│   │   │   ├── BasePage.java            # Base page object
│   │   │   ├── LoginPage.java           # Login page object
│   │   │   └── DashboardPage.java       # Dashboard page object
│   │   └── utils/
│   │       ├── BaseTest.java            # Base test class
│   │       ├── MemoryTracker.java       # AI test memory system
│   │       ├── PlaywrightHelpers.java   # 50+ helper methods
│   │       ├── PlaywrightSetup.java     # Browser management
│   │       ├── TestDataGenerator.java   # Test data provider
│   │       ├── TestCaseGenerator.java   # Auto-generate test cases
│   │       ├── FlakyTestHandler.java    # Flaky test retry logic
│   │       └── HtmlReporter.java        # Custom HTML reports
│   └── test/
│       ├── java/com/qa/
│       │   ├── auth/
│       │   │   └── LoginTests.java      # Login tests
│       │   ├── modules/
│       │   │   ├── DashboardTests.java  # Dashboard tests
│       │   │   ├── FormTests.java       # Form validation (13+)
│       │   │   ├── NavigationTests.java # Navigation tests (8+)
│       │   │   ├── ApiTests.java        # API testing (15+)
│       │   │   ├── VisualRegressionTests.java # Visual tests
│       │   │   └── AccessibilityTests.java # WCAG tests (15+)
│       │   ├── e2e/
│       │   │   └── CompleteFlowTests.java # E2E flows
│       │   └── exploratory/
│       │       └── ExploratoryTests.java # Exploratory tests
│       └── resources/
│           ├── config.properties        # Test configuration
│           └── testng.xml              # TestNG suite
├── .github/workflows/
│   └── playwright-tests.yml            # CI/CD pipeline
├── docker-compose.yml                   # Docker orchestration
├── Dockerfile                           # Container image
├── pom.xml                              # Maven configuration
└── README.md                            # Documentation
```

## 🚀 Quick Start

### Prerequisites

- Java 17+
- Maven 3.8+
- Docker (optional)

### Installation

```bash
# Clone and navigate
cd playwright-ai-testing

# Install dependencies
mvn clean install

# Download Playwright browsers
mvn exec:java -Dexec.mainClass="com.qa.utils.PlaywrightSetup"
```

### Run Tests

```bash
# Run all tests
mvn test

# Run specific test class
mvn test -Dtest=LoginTests
mvn test -Dtest=DashboardTests
mvn test -Dtest=CompleteFlowTests

# Run exploratory tests
mvn test -Dtest=ExploratoryTests

# Run with specific browser
mvn test -Dplaywright.browser=firefox

# Run in headed mode
mvn test -Dheadless=false
```

## ⚙️ Configuration

Edit `src/test/resources/config.properties`:

```properties
BASE_URL=https://your-app-url.com
BROWSER=chromium
HEADLESS=true
TIMEOUT=30000
PARALLEL_THREADS=3
SCREENSHOT_ON_FAILURE=true
VIDEO_RECORDING=false
TRACE_VIEWER=false
```

## 📝 Test Suites

### Authentication Tests (`LoginTests.java`)
- ✅ Valid login with credentials
- ✅ Invalid credentials (empty, wrong, SQL injection, XSS)
- ✅ Boundary value testing
- ✅ Session cookie validation
- ✅ Remember me functionality

### Module Tests
- **DashboardTests**: Widgets, statistics, navigation
- **FormTests**: Input validation, submissions, accessibility
- **NavigationTests**: Links, routing, breadcrumbs

### E2E Flow Tests (`CompleteFlowTests.java`)
- Login → Dashboard journey
- Form submission complete flow
- Navigation journey
- Session management flow
- Data table interaction flow
- Complete user workflow

### Exploratory Tests (`ExploratoryTests.java`)
- Auto-discovers page elements
- Tests all interactive elements
- Monitors console errors
- Tracks network requests
- Measures performance metrics

## 🐳 Docker Support

```bash
# Build image
docker build -t playwright-tests .

# Run all tests
docker-compose up

# Run specific test suite
docker-compose --profile auth up

# Run cross-browser tests
docker-compose --profile browser up

# View reports
docker-compose --profile report up
```

## 🔄 CI/CD Integration

The framework includes GitHub Actions workflow for:
- Multi-browser testing (Chromium, Firefox, WebKit)
- Parallel test execution
- Screenshot/traces upload on failure
- Security scanning
- Test memory reporting

## 🧠 Test Memory System

The `MemoryTracker` automatically:
1. Records tested modules
2. Tracks test case count
3. Monitors pass/fail ratios
4. Identifies coverage gaps
5. Suggests improvements

View memory in `src/test/resources/memory/testedModules.json`:

```json
{
  "Login Module": {
    "tested": true,
    "testCases": 25,
    "lastTested": "2024-01-15",
    "coverage": ["positive", "negative", "boundary", "security"]
  }
}
```

## 📊 Test Reports

Reports are generated in `test-output/`:
- Screenshots on failure
- Video recordings (if enabled)
- Trace viewer files
- TestNG XML reports

## 🔧 Advanced Features

### Data-Driven Testing
```java
@Test(dataProvider = "invalidCredentials")
public void testInvalidLogin(String username, String password) {
    loginPage.login(username, password);
    Assert.assertTrue(loginPage.isErrorMessageDisplayed());
}
```

### Custom Selectors
```java
// Multiple fallback selectors
private static final String USERNAME_INPUT = 
    "#username, input[name='username'], input[id='username']";
```

### Parallel Execution
```xml
<suite name="Tests" parallel="tests" thread-count="3">
```

## 🛡 Best Practices

1. **Page Object Model**: All page interactions via page objects
2. **Explicit Waits**: Never use hardcoded sleep
3. **Test Isolation**: Each test independent
4. **Retry Logic**: Built-in retry for flaky tests
5. **Memory Tracking**: Avoid duplicate coverage

## 📈 Scaling the Framework

### Add New Test Module
1. Create page object in `pages/`
2. Create test class in `tests/modules/`
3. Add to `testng.xml`
4. Update `MemoryTracker` suggestions

### Add New E2E Flow
1. Add test method in `CompleteFlowTests.java`
2. Use step-by-step approach
3. Log each step
4. Record in memory tracker

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Add tests
4. Ensure CI passes
5. Submit PR

## 📄 License

MIT License - See LICENSE file

---

**Built with ❤️ for QA Engineers**