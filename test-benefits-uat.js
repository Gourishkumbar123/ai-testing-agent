/**
 * Comprehensive Test for benefits.uat.vatechventures.com
 * AI-Powered E2E Testing Framework
 */

const { chromium } = require('playwright');
const fs = require('fs');

const BASE_URL = 'https://benefits.uat.vatechventures.com';
const USERNAME = '8147429806';
const PASSWORD = 'Vatech@123';

const report = {
    timestamp: new Date().toISOString(),
    url: BASE_URL,
    pages: [],
    flows: [],
    elements: { links: [], buttons: [], inputs: [] },
    screenshots: [],
    errors: []
};

async function waitAndScreenshot(page, name) {
    await page.waitForLoadState('networkidle').catch(() => {});
    const path = `test-output/${name}.png`;
    await page.screenshot({ path, fullPage: true });
    report.screenshots.push(path);
    return path;
}

async function exploreAllElements(page, pageName, depth = 0) {
    const maxDepth = 2;
    if (depth > maxDepth) return;
    
    const url = page.url();
    console.log(`\n${'  '.repeat(depth)}🔍 [${pageName}] ${url.split('/').pop()}`);
    
    const allButtons = await page.locator('button, [role="button"]').all();
    const allLinks = await page.locator('a[href]').all();
    const allInputs = await page.locator('input, textarea, select').all();
    
    console.log(`${'  '.repeat(depth)}   📊 Elements: ${allButtons.length} buttons, ${allLinks.length} links, ${allInputs.length} inputs`);
    
    for (const btn of allButtons) {
        const text = await btn.textContent().catch(() => '').then(t => t.trim());
        const type = await btn.getAttribute('type').catch(() => 'button');
        const disabled = await btn.isDisabled().catch(() => true);
        const visible = await btn.isVisible().catch(() => false);
        const cls = await btn.getAttribute('class').catch(() => '');
        report.elements.buttons.push({ text, type, disabled, visible, class: cls, page: pageName, url });
    }
    
    for (const link of allLinks) {
        const href = await link.getAttribute('href').catch(() => '');
        const text = await link.textContent().catch(() => '').then(t => t.trim());
        report.elements.links.push({ text, href, page: pageName, url });
    }
    
    for (const input of allInputs) {
        const type = await input.getAttribute('type').catch(() => 'text');
        const name = await input.getAttribute('name').catch(() => '');
        const placeholder = await input.getAttribute('placeholder').catch(() => '');
        const readonly = await input.getAttribute('readonly').catch(() => null);
        const disabled = await input.isDisabled().catch(() => false);
        report.elements.inputs.push({ type, name, placeholder, readonly, disabled, page: pageName, url });
    }
    
    // Click ALL visible, enabled buttons
    for (let i = 0; i < allButtons.length; i++) {
        const btn = allButtons[i];
        try {
            const visible = await btn.isVisible().catch(() => false);
            const disabled = await btn.isDisabled().catch(() => true);
            const text = await btn.textContent().catch(() => '').then(t => t.trim());
            
            if (!visible || disabled) continue;
            
            const beforeUrl = page.url();
            await btn.click({ timeout: 3000 });
            await page.waitForTimeout(800);
            const afterUrl = page.url();
            
            if (afterUrl !== beforeUrl) {
                console.log(`${'  '.repeat(depth+1)}   ✅ [${i+1}] "${text.substring(0,25)}" → ${afterUrl.split('/').pop()}`);
                report.flows.push({ type: 'navigation', from: beforeUrl, to: afterUrl, trigger: text, triggerType: 'button' });
                
                const newPageName = afterUrl.split('/').pop() || 'page';
                await exploreAllElements(page, newPageName, depth + 1);
                
                await page.goBack().catch(() => {});
                await page.waitForTimeout(500);
            } else {
                console.log(`${'  '.repeat(depth+1)}   ✅ [${i+1}] "${text.substring(0,25)}" (action)`);
                report.flows.push({ type: 'action', page: beforeUrl, trigger: text, triggerType: 'button' });
            }
        } catch (e) {
            console.log(`${'  '.repeat(depth+1)}   ⚠️  [${i+1}] ${e.message.substring(0,40)}`);
        }
        allButtons.splice(0);
        allButtons.push(...await page.locator('button, [role="button"]').all());
    }
    
    // Click ALL visible links
    for (let i = 0; i < allLinks.length; i++) {
        const link = allLinks[i];
        try {
            const href = await link.getAttribute('href').catch(() => '');
            const text = await link.textContent().catch(() => '').then(t => t.trim());
            const visible = await link.isVisible().catch(() => false);
            
            if (!visible || !href || href === '#' || href.startsWith('javascript:')) continue;
            
            const beforeUrl = page.url();
            await link.click({ timeout: 3000 });
            await page.waitForTimeout(800);
            const afterUrl = page.url();
            
            if (afterUrl !== beforeUrl) {
                console.log(`${'  '.repeat(depth+1)}   🔗 [${i+1}] "${text.substring(0,25)}" → ${afterUrl.split('/').pop()}`);
                report.flows.push({ type: 'navigation', from: beforeUrl, to: afterUrl, trigger: text, triggerType: 'link' });
                
                await page.goBack().catch(() => {});
                await page.waitForTimeout(500);
            }
        } catch (e) {
            // Skip
        }
        allLinks.splice(0);
        allLinks.push(...await page.locator('a[href]').all());
    }
    
    // Fill ALL inputs
    for (const input of allInputs) {
        try {
            const type = await input.getAttribute('type').catch(() => 'text');
            const placeholder = await input.getAttribute('placeholder').catch(() => '');
            const visible = await input.isVisible().catch(() => false);
            const disabled = await input.isDisabled().catch(() => false);
            const readonly = await input.getAttribute('readonly').catch(() => null);
            
            if (!visible || disabled || readonly) continue;
            
            let value = 'Test';
            if (type === 'email') value = 'test@vat.com';
            else if (type === 'tel') value = '9876543210';
            else if (type === 'password') value = 'TestPass123';
            
            await input.fill(value);
            report.flows.push({ type: 'input', page: url, inputType: type, placeholder, value });
        } catch (e) {
            // Skip
        }
    }
}

async function main() {
    console.log('═══════════════════════════════════════════════════════════════════════');
    console.log('🤖 AI-POWERED E2E TEST - benefits.uat.vatechventures.com');
    console.log('═══════════════════════════════════════════════════════════════════════');
    console.log(`\n🔗 URL: ${BASE_URL}`);
    console.log(`👤 User: ${USERNAME}\n`);

    const startTime = Date.now();
    let browser;

    try {
        browser = await chromium.launch({ headless: true });
        const context = await browser.newContext({ viewport: { width: 1920, height: 1080 } });
        const page = await context.newPage();

        page.on('console', msg => {
            if (msg.type() === 'error') {
                report.errors.push({ type: 'console', message: msg.text() });
            }
        });

        page.on('response', resp => {
            if (resp.status() >= 400) {
                report.errors.push({ type: 'network', status: resp.status(), url: resp.url() });
            }
        });

        // 1. Load initial page
        console.log('📋 STEP 1: Loading Application');
        await page.goto(BASE_URL, { waitUntil: 'networkidle', timeout: 30000 });
        await waitAndScreenshot(page, '01-login-page');
        
        const title = await page.title();
        const url = page.url();
        console.log(`✅ Title: ${title}`);
        console.log(`✅ URL: ${url}`);
        report.pages.push({ url, title, step: 'login' });

        // 2. Explore login page
        console.log('\n📋 STEP 2: Exploring Login Page');
        await exploreAllElements(page, 'Login Page', 0);

        // 3. Login with real credentials
        console.log('\n📋 STEP 3: Login Flow');
        
        const usernameInput = page.locator('input:not([readonly]):not([type="hidden"])').first();
        if (await usernameInput.isVisible().catch(() => false)) {
            await usernameInput.fill(USERNAME);
            console.log(`   ✅ Entered username: ${USERNAME}`);
            
            await page.locator('button[type="submit"]').first().click();
            console.log('   ✅ Clicked Next');
            
            // Wait for password page to fully load
            await page.waitForTimeout(3000);
            await page.waitForSelector('input[type="password"]', { timeout: 10000 }).catch(() => {});
            await waitAndScreenshot(page, '02-password-page');
            
            const pwdInput = page.locator('input[type="password"]').first();
            if (await pwdInput.isVisible().catch(() => false)) {
                await pwdInput.fill(PASSWORD);
                console.log('   ✅ Entered password');
                
                await page.locator('button[type="submit"]').first().click();
                console.log('   ✅ Clicked Login');
                
                // Wait for navigation away from login
                await page.waitForTimeout(5000);
                await waitAndScreenshot(page, '03-after-login');
                
                const currentUrl = page.url();
                console.log(`   📍 URL: ${currentUrl}`);
                
                if (!currentUrl.includes('login')) {
                    console.log('   ✅ LOGIN SUCCESS!');
                    report.flows.push({ type: 'login_success', from: BASE_URL, to: currentUrl });
                    report.pages.push({ url: currentUrl, title: await page.title(), step: 'dashboard' });
                    
                    // 4. Explore Dashboard
                    console.log('\n📋 STEP 4: Exploring Dashboard');
                    await exploreAllElements(page, 'Dashboard', 0);
                    await waitAndScreenshot(page, '04-dashboard-explored');
                    
                    // 5. Try navigation menu items
                    console.log('\n📋 STEP 5: Testing Navigation');
                    const menuButtons = await page.locator('nav button, header button, [role="navigation"] button').all();
                    console.log(`   Found ${menuButtons.length} menu buttons`);
                    
                    for (let i = 0; i < Math.min(menuButtons.length, 10); i++) {
                        const btn = menuButtons[i];
                        try {
                            const visible = await btn.isVisible().catch(() => false);
                            if (!visible) continue;
                            
                            const text = await btn.textContent().catch(() => '').then(t => t.trim());
                            if (!text) continue;
                            
                            const beforeUrl = page.url();
                            await btn.click({ timeout: 3000 });
                            await page.waitForTimeout(1000);
                            const afterUrl = page.url();
                            
                            if (afterUrl !== beforeUrl) {
                                console.log(`   ✅ Menu: "${text}" → ${afterUrl.split('/').pop()}`);
                                report.flows.push({ type: 'menu_nav', from: beforeUrl, to: afterUrl, trigger: text });
                                await page.goBack().catch(() => {});
                                await page.waitForTimeout(500);
                            }
                        } catch (e) {
                            // Skip
                        }
                        menuButtons.splice(0);
                        menuButtons.push(...await page.locator('nav button, header button').all());
                    }
                    
                } else {
                    console.log('   ⚠️ Still on login page - checking for errors');
                    const errorEl = await page.locator('.error, [role="alert"], .hw-error, .message').first().textContent().catch(() => '');
                    if (errorEl) console.log(`   Error: ${errorEl}`);
                }
            }
        }

        // 6. Responsive Test
        console.log('\n📋 STEP 6: Responsive Design');
        const viewports = [
            { w: 1920, h: 1080, name: 'Desktop' },
            { w: 768, h: 1024, name: 'Tablet' },
            { w: 375, h: 667, name: 'Mobile' }
        ];
        
        for (const vp of viewports) {
            await page.setViewportSize({ width: vp.w, height: vp.h });
            await page.waitForTimeout(300);
            await page.screenshot({ path: `test-output/responsive-${vp.name.toLowerCase()}.png` });
            console.log(`   ✅ ${vp.name} (${vp.w}x${vp.h})`);
        }

        // 7. Performance
        console.log('\n📋 STEP 7: Performance Metrics');
        const metrics = await page.evaluate(() => ({
            domContentLoaded: performance.timing.domContentLoadedEventEnd - performance.timing.navigationStart,
            loadComplete: performance.timing.loadEventEnd - performance.timing.navigationStart
        }));
        console.log(`   DOM Content Loaded: ${metrics.domContentLoaded}ms`);
        console.log(`   Load Complete: ${metrics.loadComplete}ms`);

    } catch (e) {
        console.error('\n❌ Error:', e.message);
        report.errors.push({ type: 'fatal', message: e.message });
    } finally {
        if (browser) await browser.close();
    }

    const duration = ((Date.now() - startTime) / 1000).toFixed(2);

    // Report
    console.log('\n═══════════════════════════════════════════════════════════════════════');
    console.log('📊 TEST REPORT');
    console.log('═══════════════════════════════════════════════════════════════════════');
    
    console.log(`\n⏱️  Duration: ${duration}s`);
    
    console.log(`\n📄 Pages Visited: ${report.pages.length}`);
    report.pages.forEach(p => console.log(`   - ${p.step}: ${p.url.split('/').pop()} "${p.title}"`));
    
    console.log(`\n🔀 Flows Discovered: ${report.flows.length}`);
    report.flows.forEach((f, i) => {
        if (f.type === 'login_success') console.log(`   ${i+1}. 🔐 LOGIN SUCCESS`);
        else if (f.type === 'navigation') console.log(`   ${i+1}. → ${f.from.split('/').pop()} → ${f.to.split('/').pop()} ("${f.trigger}")`);
        else if (f.type === 'menu_nav') console.log(`   ${i+1}. 📋 Menu: "${f.trigger}"`);
        else console.log(`   ${i+1}. ${f.type}: "${f.trigger || f.placeholder}"`);
    });
    
    console.log(`\n📊 Elements:`);
    const uniqueButtons = [...new Set(report.elements.buttons.filter(b => b.visible && !b.disabled).map(b => b.text))];
    const uniqueLinks = [...new Set(report.elements.links.map(l => l.text))];
    console.log(`   Visible Buttons: ${uniqueButtons.length}`);
    uniqueButtons.forEach(b => console.log(`      - "${b.substring(0, 35)}"`));
    console.log(`   Links: ${uniqueLinks.length}`);
    uniqueLinks.forEach(l => {
        const href = report.elements.links.find(e => e.text === l)?.href || '';
        console.log(`      - "${l.substring(0, 25)}" → ${href.substring(0, 40)}`);
    });
    
    console.log(`\n📸 Screenshots: ${report.screenshots.length}`);
    report.screenshots.forEach(s => console.log(`   - ${s}`));
    
    console.log(`\n⚠️ Errors: ${report.errors.length}`);
    report.errors.forEach(e => console.log(`   - [${e.type}] ${e.message || e.status}`));

    fs.writeFileSync('test-output/benefits-uat-report.json', JSON.stringify(report, null, 2));
    console.log('\n📄 Report: test-output/benefits-uat-report.json');

    console.log('\n═══════════════════════════════════════════════════════════════════════\n');
}

main();