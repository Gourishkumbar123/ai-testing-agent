/**
 * VATECH Benefits - Complete Exploration Test
 */

const { chromium } = require('playwright');
const fs = require('fs');

const BASE_URL = 'https://benefits.uat.vatechventures.com';

const report = {
    timestamp: new Date().toISOString(),
    url: BASE_URL,
    pages: [],
    flows: [],
    elements: { links: [], buttons: [] }
};

async function main() {
    console.log('═══════════════════════════════════════════════════════════════');
    console.log('🤖 AI-POWERED E2E TEST - VATECH BENEFITS');
    console.log('═══════════════════════════════════════════════════════════════\n');

    const browser = await chromium.launch({ headless: true });
    const context = await browser.newContext({ viewport: { width: 1920, height: 1080 } });
    const page = await context.newPage();

    // Track errors
    page.on('console', msg => {
        if (msg.type() === 'error') {
            console.log(`[ERROR] ${msg.text().substring(0, 80)}`);
        }
    });

    try {
        // 1. Load login page
        console.log('📋 Loading login page...');
        await page.goto(BASE_URL, { waitUntil: 'networkidle', timeout: 30000 });
        await page.screenshot({ path: 'test-output/01-login-page.png', fullPage: true });
        
        const title = await page.title();
        const loginUrl = page.url();
        console.log(`✅ Title: ${title}`);
        console.log(`✅ URL: ${loginUrl}`);
        report.pages.push({ url: loginUrl, title, step: 'login' });

        // 2. Count all elements on login page
        const loginLinks = await page.locator('a[href]').count();
        const loginButtons = await page.locator('button').count();
        const loginInputs = await page.locator('input').count();
        console.log(`\n📊 Login Page Elements:`);
        console.log(`   Links: ${loginLinks}`);
        console.log(`   Buttons: ${loginButtons}`);
        console.log(`   Inputs: ${loginInputs}`);

        // 3. Click each button on login page
        console.log('\n🖱️  Testing buttons on login page:');
        const buttons = await page.locator('button').all();
        for (let i = 0; i < buttons.length; i++) {
            const btn = buttons[i];
            const text = await btn.textContent().catch(() => '');
            const type = await btn.getAttribute('type').catch(() => 'button');
            const disabled = await btn.isDisabled().catch(() => true);
            const visible = await btn.isVisible().catch(() => false);
            
            console.log(`   [${i+1}] Button: "${text.trim().substring(0, 30)}" (${type}) ${disabled ? '- DISABLED' : ''}`);
            
            if (visible && !disabled) {
                report.elements.buttons.push({ text: text.trim(), page: 'login' });
            }
        }

        // 4. Click each link on login page
        console.log('\n🔗 Testing links on login page:');
        const links = await page.locator('a[href]').all();
        for (let i = 0; i < links.length; i++) {
            const link = links[i];
            const href = await link.getAttribute('href').catch(() => '');
            const text = await link.textContent().catch(() => '');
            console.log(`   [${i+1}] Link: "${text.trim().substring(0, 30)}" → ${href}`);
            
            report.elements.links.push({ text: text.trim(), href, page: 'login' });
        }

        // 5. Perform login
        console.log('\n📋 Performing login flow:');
        const input = page.locator('input:not([readonly])').first();
        if (await input.isVisible().catch(() => false)) {
            await input.fill('9876543210');
            console.log('✅ Entered phone number');
            
            await page.locator('button[type="submit"]').first().click();
            await page.waitForTimeout(2000);
            await page.screenshot({ path: 'test-output/02-after-username.png', fullPage: true });
            
            const pwdInput = page.locator('input[type="password"]').first();
            if (await pwdInput.isVisible().catch(() => false)) {
                await pwdInput.fill('TestPass123');
                console.log('✅ Entered password');
                
                await page.locator('button[type="submit"]').first().click();
                await page.waitForTimeout(3000);
                await page.screenshot({ path: 'test-output/03-after-login.png', fullPage: true });
                
                const currentUrl = page.url();
                console.log(`📍 Current URL: ${currentUrl}`);
                
                if (!currentUrl.includes('login')) {
                    console.log('✅ LOGIN SUCCESS!');
                    report.flows.push({ type: 'login_success', from: BASE_URL, to: currentUrl });
                    
                    // 6. Explore dashboard
                    console.log('\n📋 Exploring dashboard:');
                    const dashLinks = await page.locator('a[href]').count();
                    const dashButtons = await page.locator('button').count();
                    const dashInputs = await page.locator('input').count();
                    console.log(`   Links: ${dashLinks}`);
                    console.log(`   Buttons: ${dashButtons}`);
                    console.log(`   Inputs: ${dashInputs}`);
                    
                    report.pages.push({ url: currentUrl, title: await page.title(), step: 'dashboard' });
                    
                    // Click dashboard buttons
                    const dashBtns = await page.locator('button').all();
                    for (let i = 0; i < dashBtns.length; i++) {
                        const btn = dashBtns[i];
                        const text = await btn.textContent().catch(() => '');
                        const visible = await btn.isVisible().catch(() => false);
                        if (visible) {
                            try {
                                await btn.click({ timeout: 2000 });
                                await page.waitForTimeout(500);
                                const newUrl = page.url();
                                if (newUrl !== currentUrl) {
                                    console.log(`   ✅ Navigated: "${text.trim().substring(0, 20)}" → ${newUrl.split('/').pop()}`);
                                    report.flows.push({ type: 'button_nav', from: currentUrl, to: newUrl, element: text.trim() });
                                    await page.goBack();
                                    await page.waitForTimeout(300);
                                }
                            } catch (e) {
                                console.log(`   ⚠️  "${text.trim().substring(0, 20)}": ${e.message.substring(0, 40)}`);
                            }
                        }
                    }
                    
                } else {
                    console.log('⚠️ Login may have failed');
                    const error = await page.locator('.error, [role="alert"]').first().textContent().catch(() => '');
                    if (error) console.log(`   Error: ${error}`);
                }
            }
        }

    } catch (e) {
        console.error('\n❌ Error:', e.message);
        report.error = e.message;
    } finally {
        await browser.close();
    }

    // Summary
    console.log('\n═══════════════════════════════════════════════════════════════');
    console.log('📊 EXPLORATION SUMMARY');
    console.log('═══════════════════════════════════════════════════════════════');
    console.log(`\nPages Visited: ${report.pages.length}`);
    report.pages.forEach(p => console.log(`   - ${p.step}: ${p.url.split('/').pop()}`));
    
    console.log(`\nFlows Discovered: ${report.flows.length}`);
    report.flows.forEach((f, i) => {
        if (f.type === 'login_success') console.log(`   ${i+1}. 🔐 Login Success`);
        else console.log(`   ${i+1}. 🖱️ ${f.element?.substring(0, 20)}: ${f.from?.split('/').pop()} → ${f.to?.split('/').pop()}`);
    });
    
    console.log(`\nElements Found:`);
    console.log(`   Links: ${report.elements.links.length}`);
    console.log(`   Buttons: ${report.elements.buttons.length}`);

    // Save report
    fs.writeFileSync('test-output/vatech-complete-report.json', JSON.stringify(report, null, 2));
    console.log('\n📄 Report saved: test-output/vatech-complete-report.json');
    
    console.log('\n═══════════════════════════════════════════════════════════════\n');
}

main();
