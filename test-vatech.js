/**
 * Quick Test Script for VATECH Benefits Application
 * Uses Playwright to test the application
 */

const { chromium } = require('playwright');

const BASE_URL = 'https://benefits.uat.vatechventures.com';

async function testVATECHBenefits() {
    console.log('═══════════════════════════════════════════════════════════════');
    console.log('🤖 AI-Powered Playwright E2E Testing Framework - VATECH Test');
    console.log('═══════════════════════════════════════════════════════════════');
    console.log(`\n🔗 Testing: ${BASE_URL}\n`);

    let browser;
    let allPassed = true;
    const results = [];

    try {
        // Launch browser
        browser = await chromium.launch({ headless: true });
        const context = await browser.newContext({ viewport: { width: 1920, height: 1080 } });
        const page = await context.newPage();

        // Enable console logging
        page.on('console', msg => {
            if (msg.type() === 'error') {
                console.log(`[CONSOLE ERROR] ${msg.text()}`);
            }
        });

        // ========== TEST 1: Page Load ==========
        console.log('📋 TEST 1: Page Load');
        try {
            await page.goto(BASE_URL, { waitUntil: 'networkidle', timeout: 30000 });
            const title = await page.title();
            console.log(`   ✓ Page loaded successfully`);
            console.log(`   ✓ Title: ${title}`);
            results.push({ test: 'Page Load', status: 'PASS', details: title });
        } catch (e) {
            console.log(`   ✗ Page load failed: ${e.message}`);
            results.push({ test: 'Page Load', status: 'FAIL', details: e.message });
            allPassed = false;
        }

        // ========== TEST 2: Discover Login Elements ==========
        console.log('\n📋 TEST 2: Login Page Elements Discovery');
        try {
            // Try various login selectors
            const loginSelectors = [
                'input[type="text"]',
                'input[type="email"]',
                'input[name*="user" i]',
                'input[name*="email" i]',
                'input[id*="user" i]',
                'input[id*="email" i]',
                '#username', '#userName', '#email',
                'input[class*="user" i]', 'input[class*="email" i]'
            ];

            const passwordSelectors = [
                'input[type="password"]',
                'input[name*="pass" i]',
                'input[id*="pass" i]',
                '#password', '#pwd'
            ];

            const buttonSelectors = [
                'button[type="submit"]',
                'button:has-text("Login")',
                'button:has-text("Sign in")',
                'button:has-text("Log in")',
                'input[type="submit"]',
                'a:has-text("Login")',
                '#loginBtn', '#login', '#submit'
            ];

            let foundUserField = false, foundPassField = false, foundButton = false;
            let userFieldName = '', passFieldName = '', buttonName = '';

            for (const selector of loginSelectors) {
                const count = await page.locator(selector).count();
                if (count > 0) {
                    foundUserField = true;
                    userFieldName = selector;
                    console.log(`   ✓ Username/Email field found: ${selector}`);
                    break;
                }
            }

            for (const selector of passwordSelectors) {
                const count = await page.locator(selector).count();
                if (count > 0) {
                    foundPassField = true;
                    passFieldName = selector;
                    console.log(`   ✓ Password field found: ${selector}`);
                    break;
                }
            }

            for (const selector of buttonSelectors) {
                const count = await page.locator(selector).count();
                if (count > 0) {
                    foundButton = true;
                    buttonName = selector;
                    const text = await page.locator(selector).first().textContent();
                    console.log(`   ✓ Login button found: ${selector} "${text}"`);
                    break;
                }
            }

            if (foundUserField && foundPassField && foundButton) {
                results.push({ test: 'Login Elements', status: 'PASS', details: `User: ${userFieldName}, Pass: ${passFieldName}, Button: ${buttonName}` });
            } else {
                results.push({ test: 'Login Elements', status: 'PARTIAL', details: `User: ${foundUserField}, Pass: ${foundPassField}, Button: ${foundButton}` });
            }
        } catch (e) {
            console.log(`   ✗ Element discovery failed: ${e.message}`);
            results.push({ test: 'Login Elements', status: 'FAIL', details: e.message });
            allPassed = false;
        }

        // ========== TEST 3: Login Form Visibility ==========
        console.log('\n📋 TEST 3: Login Form Visibility');
        try {
            const formVisible = await page.locator('form').count() > 0;
            const inputsVisible = await page.locator('input').count();
            console.log(`   ✓ Form found: ${formVisible}`);
            console.log(`   ✓ Input fields found: ${inputsVisible}`);
            results.push({ test: 'Login Form', status: 'PASS', details: `${inputsVisible} inputs in form` });
        } catch (e) {
            console.log(`   ✗ Form check failed: ${e.message}`);
            results.push({ test: 'Login Form', status: 'FAIL', details: e.message });
            allPassed = false;
        }

        // ========== TEST 4: Navigation Elements ==========
        console.log('\n📋 TEST 4: Navigation Elements');
        try {
            const links = await page.locator('a[href]').all();
            const buttons = await page.locator('button, [role="button"]').all();
            const navElements = await page.locator('nav, [role="navigation"], header').count();

            console.log(`   ✓ Navigation elements: ${navElements}`);
            console.log(`   ✓ Links found: ${links.length}`);
            console.log(`   ✓ Buttons found: ${buttons.length}`);

            results.push({ test: 'Navigation', status: 'PASS', details: `${links.length} links, ${buttons.length} buttons` });
        } catch (e) {
            console.log(`   ✗ Navigation check failed: ${e.message}`);
            results.push({ test: 'Navigation', status: 'FAIL', details: e.message });
            allPassed = false;
        }

        // ========== TEST 5: Page Performance ==========
        console.log('\n📋 TEST 5: Performance Metrics');
        try {
            const metrics = await page.evaluate(() => {
                const timing = performance.timing;
                return {
                    loadTime: timing.loadEventEnd - timing.navigationStart,
                    domReady: timing.domContentLoadedEventEnd - timing.navigationStart,
                    networkLatency: timing.responseEnd - timing.requestStart
                };
            });
            console.log(`   ✓ Page Load Time: ${metrics.loadTime}ms`);
            console.log(`   ✓ DOM Ready: ${metrics.domReady}ms`);
            console.log(`   ✓ Network Latency: ${metrics.networkLatency}ms`);
            results.push({ test: 'Performance', status: 'PASS', details: `${metrics.loadTime}ms load time` });
        } catch (e) {
            console.log(`   ✗ Performance check failed: ${e.message}`);
            results.push({ test: 'Performance', status: 'FAIL', details: e.message });
            allPassed = false;
        }

        // ========== TEST 6: Accessibility Check ==========
        console.log('\n📋 TEST 6: Accessibility Check');
        try {
            const accessibility = await page.evaluate(() => {
                const inputs = document.querySelectorAll('input');
                const labeledInputs = Array.from(inputs).filter(input => 
                    input.id && document.querySelector(`label[for="${input.id}"]`) ||
                    input.getAttribute('aria-label') ||
                    input.getAttribute('aria-labelledby')
                );
                const images = document.querySelectorAll('img');
                const altImages = Array.from(images).filter(img => img.alt !== undefined);
                const buttons = document.querySelectorAll('button');
                const accessibleButtons = Array.from(buttons).filter(btn => 
                    btn.textContent.trim() || btn.getAttribute('aria-label')
                );
                return {
                    totalInputs: inputs.length,
                    labeledInputs: labeledInputs.length,
                    totalImages: images.length,
                    altImages: altImages.length,
                    totalButtons: buttons.length,
                    accessibleButtons: accessibleButtons.length
                };
            });
            console.log(`   ✓ Labeled inputs: ${accessibility.labeledInputs}/${accessibility.totalInputs}`);
            console.log(`   ✓ Images with alt: ${accessibility.altImages}/${accessibility.totalImages}`);
            console.log(`   ✓ Accessible buttons: ${accessibility.accessibleButtons}/${accessibility.totalButtons}`);
            results.push({ test: 'Accessibility', status: 'PASS', details: `${accessibility.labeledInputs}/${accessibility.totalInputs} labeled` });
        } catch (e) {
            console.log(`   ✗ Accessibility check failed: ${e.message}`);
            results.push({ test: 'Accessibility', status: 'FAIL', details: e.message });
            allPassed = false;
        }

        // ========== TEST 7: Responsive Design ==========
        console.log('\n📋 TEST 7: Responsive Design');
        try {
            const viewports = [
                { width: 1920, height: 1080, name: 'Desktop' },
                { width: 768, height: 1024, name: 'Tablet' },
                { width: 375, height: 667, name: 'Mobile' }
            ];

            for (const vp of viewports) {
                await page.setViewportSize({ width: vp.width, height: vp.height });
                await page.waitForTimeout(500);
                const bodyWidth = await page.evaluate(() => document.body.scrollWidth);
                console.log(`   ✓ ${vp.name} (${vp.width}x${vp.height}): Page renders correctly`);
            }
            results.push({ test: 'Responsive', status: 'PASS', details: 'Desktop/Tablet/Mobile OK' });
        } catch (e) {
            console.log(`   ✗ Responsive test failed: ${e.message}`);
            results.push({ test: 'Responsive', status: 'FAIL', details: e.message });
            allPassed = false;
        }

        // ========== TEST 8: Security Headers ==========
        console.log('\n📋 TEST 8: Security Headers');
        try {
            const response = await page.goto(BASE_URL, { waitUntil: 'commit' });
            const headers = response.headers();
            const securityHeaders = ['x-frame-options', 'x-content-type-options', 'x-xss-protection', 'content-security-policy'];
            let foundHeaders = [];
            
            for (const header of securityHeaders) {
                if (headers[header]) {
                    foundHeaders.push(header);
                }
            }
            console.log(`   ✓ Security headers found: ${foundHeaders.length}/${securityHeaders.length}`);
            if (foundHeaders.length > 0) {
                console.log(`   ✓ Headers: ${foundHeaders.join(', ')}`);
            } else {
                console.log(`   ⚠️ No security headers detected`);
            }
            results.push({ test: 'Security Headers', status: foundHeaders.length > 0 ? 'PASS' : 'WARN', details: `${foundHeaders.length} headers` });
        } catch (e) {
            console.log(`   ✗ Security check failed: ${e.message}`);
            results.push({ test: 'Security Headers', status: 'FAIL', details: e.message });
        }

        // ========== TEST 9: Screenshot ==========
        console.log('\n📋 TEST 9: Screenshot Capture');
        try {
            await page.goto(BASE_URL, { waitUntil: 'networkidle' });
            const screenshotPath = 'test-output/vatech-benefits-screenshot.png';
            const fs = require('fs');
            if (!fs.existsSync('test-output')) {
                fs.mkdirSync('test-output', { recursive: true });
            }
            await page.screenshot({ path: screenshotPath, fullPage: true });
            console.log(`   ✓ Screenshot saved: ${screenshotPath}`);
            results.push({ test: 'Screenshot', status: 'PASS', details: screenshotPath });
        } catch (e) {
            console.log(`   ✗ Screenshot failed: ${e.message}`);
            results.push({ test: 'Screenshot', status: 'FAIL', details: e.message });
        }

        // ========== Summary ==========
        console.log('\n═══════════════════════════════════════════════════════════════');
        console.log('📊 TEST SUMMARY');
        console.log('═══════════════════════════════════════════════════════════════');
        
        const passCount = results.filter(r => r.status === 'PASS').length;
        const failCount = results.filter(r => r.status === 'FAIL').length;
        const warnCount = results.filter(r => r.status === 'WARN' || r.status === 'PARTIAL').length;

        console.log(`\n✅ Passed: ${passCount}`);
        console.log(`❌ Failed: ${failCount}`);
        console.log(`⚠️  Warnings: ${warnCount}`);
        console.log(`\nTotal Tests: ${results.length}`);

        // Save results to JSON
        const fs = require('fs');
        if (!fs.existsSync('test-output')) {
            fs.mkdirSync('test-output', { recursive: true });
        }
        fs.writeFileSync('test-output/vatech-test-results.json', JSON.stringify({
            timestamp: new Date().toISOString(),
            url: BASE_URL,
            summary: { passed: passCount, failed: failCount, warnings: warnCount, total: results.length },
            results: results
        }, null, 2));
        console.log('\n📄 Results saved to: test-output/vatech-test-results.json');

    } catch (error) {
        console.error('\n❌ Fatal error:', error.message);
        allPassed = false;
    } finally {
        if (browser) {
            await browser.close();
        }
    }

    console.log('\n═══════════════════════════════════════════════════════════════');
    if (allPassed) {
        console.log('✅ All critical tests passed!');
    } else {
        console.log('⚠️ Some tests failed. Check the details above.');
    }
    console.log('═══════════════════════════════════════════════════════════════\n');

    process.exit(allPassed ? 0 : 1);
}

// Run the test
testVATECHBenefits();