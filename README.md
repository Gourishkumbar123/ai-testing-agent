# 🤖 AI-Powered Playwright E2E Testing Framework (Java)

A production-ready, intelligent Playwright automation framework built with Java for comprehensive end-to-end testing of web applications.

## ✨ Features

- **🔐 Complete Authentication Testing**
  - Valid/Invalid login scenarios
  - Session persistence and token management
  - Security testing (XSS, SQL injection prevention)
  - Boundary value testing

- **🧠 Intelligent Test Memory System**
  - Tracks tested modules and coverage
  - Avoids duplicate testing
  - Identifies missing test scenarios
  - Generates improvement suggestions

- **🔎 AI-Driven Exploratory Testing**
  - Automatically discovers page elements
  - Tests all interactive elements
  - Identifies UI bugs and inconsistencies
  - Monitors console errors and network failures

- **📊 Comprehensive Test Coverage**
  - Login Module
  - Dashboard Module
  - Navigation Module
  - Forms Module
  - Data Tables Module
  - Modals and Dialogs
  - API Integration

- **🧪 API Testing**
  - REST API endpoint testing
  - GET/POST/PUT/PATCH/DELETE requests
  - Authentication endpoints
  - Error handling and validation
  - Performance metrics

- **🎨 Visual Regression Testing**
  - Full page screenshots
  - Element screenshots
  - Responsive design testing
  - Theme comparison (light/dark)
  - Before/after comparison

- **♿ Accessibility Testing (WCAG)**
  - Semantic HTML structure
  - Form labels and ARIA
  - Keyboard navigation
  - Focus management
  - Color contrast

- **🔄 End-to-End Flows**
  - Complete user journeys
  - Multi-step workflows
  - Session management
  - Data validation

- **⚡ Advanced Features**
  - **Flaky Test Handler** - Automatic retry with smart backoff
  - **Test Case Generator** - Auto-generate test cases from discoveries
  - **Custom HTML Reporter** - Beautiful interactive reports
  - **Memory Tracker** - Track coverage and suggest improvements

- **🛠 Production-Ready Features**
  - Multi-browser support (Chromium, Firefox, WebKit)
  - Parallel test execution
  - Screenshot and video recording
  - Trace viewer integration
  - CI/CD ready (GitHub Actions)
  - Docker support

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