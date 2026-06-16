const { chromium } = require('playwright');
const fs = require('fs');

const BASE_URL = 'https://benefits.uat.vatechventures.com';
const USERNAME = '8147429806';
const PASSWORD = 'Vatech@123';

const report = {
    timestamp: new Date().toISOString(),
    pages: [],
    flows: [],
    elements: { buttons: [], links: [] },
    screenshots: [],
    errors: []
};

async function takeScreenshot(page, name) {
    await page.waitForLoadState('networkidle').catch(() => {});
    const path = `test-output/${name}.png`;
    await page.screenshot({ path, fullPage: true });
    report.screenshots.push(path);
    return path;
}

async function explorePage(page, pageName) {
    const url = page.url();
    console.log(`\n🔍 ${pageName}: ${url.split('/').pop()}`);
    
    const buttons = await page.locator('button').all();
    const links = await page.locator('a[href]').all();
    
    console.log(`   📊 ${buttons.length} buttons, ${links.length} links`);
    
    for (const btn of buttons) {
        const text = await btn.textContent().catch(() => '').then(t => t.trim());
        const visible = await btn.isVisible().catch(() => false);
        if (visible && text) {
            report.elements.buttons.push({ text, page: pageName });
        }
    }
    
    for (const link of links) {
        const href = await link.getAttribute('href').catch(() => '');
        const text = await link.textContent().catch(() => '').then(t => t.trim());
        if (text && href) {
            report.elements.links.push({ text, href, page: pageName });
        }
    }
    
    // Click buttons and record navigation
    for (const btn of buttons) {
        try {
            const visible = await btn.isVisible().catch(() => false);
            const disabled = await btn.isDisabled().catch(() => true);
            const text = await btn.textContent().catch(() => '').then(t => t.trim());
            
            if (!visible || disabled || !text) continue;
            
            const beforeUrl = page.url();
            await btn.click({ timeout: 2000 });
            await page.waitForTimeout(1000);
            const afterUrl = page.url();
            
            if (afterUrl !== beforeUrl) {
                console.log(`   ✅ "${text}" → ${afterUrl.split('/').pop()}`);
                report.flows.push({ from: beforeUrl, to: afterUrl, trigger: text, type: 'button' });
                await page.goBack().catch(() => {});
                await page.waitForTimeout(500);
            }
        } catch (e) {}
        buttons.splice(0);
        buttons.push(...await page.locator('button').all());
    }
}

async function main() {
    console.log('═══════════════════════════════════════════════════════════════════════');
    console.log('🤖 COMPLETE E2E TEST - benefits.uat.vatechventures.com');
    console.log('═══════════════════════════════════════════════════════════════════════');
    console.log(`\n🔗 ${BASE_URL}`);
    console.log(`👤 ${USERNAME}\n`);

    const startTime = Date.now();
    let browser;

    try {
        browser = await chromium.launch({ headless: true });
        const page = await browser.newPage();
        
        page.on('console', msg => {
            if (msg.type() === 'error') report.errors.push(msg.text());
        });

        // 1. Load login page
        console.log('📋 STEP 1: Login Page');
        await page.goto(BASE_URL, { waitUntil: 'networkidle' });
        await takeScreenshot(page, '01-login');
        report.pages.push({ url: page.url(), title: await page.title() });
        console.log(`   ✅ ${await page.title()}`);
        
        // 2. Explore login page
        await explorePage(page, 'Login');

        // 3. Login
        console.log('\n📋 STEP 2: Logging In');
        
        // Fill phone number (last editable text input)
        const phoneInput = page.locator('input[type="text"]:not([readonly])').last();
        await phoneInput.fill(USERNAME);
        console.log(`   ✅ Phone: ${USERNAME}`);
        
        await page.locator('button[type="submit"]').first().click();
        console.log('   ✅ Clicked Next');
        await page.waitForTimeout(3000);
        
        // Fill password
        const pwdInput = page.locator('input[type="password"]').first();
        if (await pwdInput.isVisible().catch(() => false)) {
            await pwdInput.fill(PASSWORD);
            console.log('   ✅ Password entered');
            await takeScreenshot(page, '02-password');
            
            await page.locator('button[type="submit"]').first().click();
            console.log('   ✅ Clicked Login');
            await page.waitForTimeout(5000);
            
            const loginUrl = page.url();
            console.log(`   📍 ${loginUrl.split('/').pop()}`);
            
            // 4. Handle multiprofile page
            if (loginUrl.includes('multiprofilepage')) {
                console.log('\n📋 STEP 3: Profile Selection');
                await takeScreenshot(page, '03-profiles');
                
                // Click first profile option
                const profileBtn = page.locator('button, .card, [role="button"]').first();
                if (await profileBtn.isVisible().catch(() => false)) {
                    await profileBtn.click();
                    console.log('   ✅ Selected profile');
                    await page.waitForTimeout(3000);
                }
            }
            
            // 5. Dashboard exploration
            if (!page.url().includes('login')) {
                console.log('\n📋 STEP 4: Dashboard');
                await takeScreenshot(page, '04-dashboard');
                report.pages.push({ url: page.url(), title: await page.title() });
                report.flows.push({ type: 'login_success' });
                console.log(`   ✅ LOGIN SUCCESS - ${await page.title()}`);
                
                await explorePage(page, 'Dashboard');
                
                // 6. Navigation menu
                console.log('\n📋 STEP 5: Navigation Menu');
                const menuItems = await page.locator('nav button, header button').all();
                console.log(`   Found ${menuItems.length} menu items`);
                
                for (const item of menuItems.slice(0, 8)) {
                    try {
                        const text = await item.textContent().catch(() => '').then(t => t.trim());
                        const visible = await item.isVisible().catch(() => false);
                        if (visible && text) {
                            const before = page.url();
                            await item.click({ timeout: 2000 });
                            await page.waitForTimeout(1000);
                            if (page.url() !== before) {
                                console.log(`   ✅ "${text}" → ${page.url().split('/').pop()}`);
                                await page.goBack().catch(() => {});
                            }
                        }
                    } catch (e) {}
                    menuItems.splice(0);
                    menuItems.push(...await page.locator('nav button, header button').all());
                }
            }
        }

        // 7. Responsive
        console.log('\n📋 STEP 6: Responsive');
        for (const [w, h, n] of [[1920, 1080, 'desktop'], [768, 1024, 'tablet'], [375, 667, 'mobile']]) {
            await page.setViewportSize({ width: w, height: h });
            await page.waitForTimeout(300);
            await page.screenshot({ path: `test-output/responsive-${n}.png` });
            console.log(`   ✅ ${n}`);
        }

        // 8. Performance
        console.log('\n📋 STEP 7: Performance');
        const perf = await page.evaluate(() => ({
            dom: performance.timing.domContentLoadedEventEnd - performance.timing.navigationStart,
            load: performance.timing.loadEventEnd - performance.timing.navigationStart
        }));
        console.log(`   DOM: ${perf.dom}ms, Load: ${perf.load}ms`);

    } catch (e) {
        console.error('\n❌ Error:', e.message);
        report.errors.push(e.message);
    } finally {
        if (browser) await browser.close();
    }

    // Report
    console.log('\n═══════════════════════════════════════════════════════════════════════');
    console.log('📊 TEST RESULTS');
    console.log('═══════════════════════════════════════════════════════════════════════');
    
    console.log(`\n⏱️  ${((Date.now() - startTime) / 1000).toFixed(1)}s`);
    
    console.log(`\n📄 Pages: ${report.pages.length}`);
    report.pages.forEach(p => console.log(`   - ${p.title}`));
    
    console.log(`\n🔀 Flows: ${report.flows.length}`);
    report.flows.forEach((f, i) => {
        if (f.type === 'login_success') console.log(`   ${i+1}. 🔐 LOGIN SUCCESS`);
        else console.log(`   ${i+1}. → ${f.from?.split('/').pop()} → ${f.to?.split('/').pop()} ("${f.trigger}")`);
    });
    
    console.log(`\n📊 Elements:`);
    const btns = [...new Set(report.elements.buttons.map(b => b.text).filter(t => t))];
    const lnks = [...new Set(report.elements.links.map(l => l.text).filter(t => t))];
    console.log(`   Buttons: ${btns.length}`);
    btns.slice(0, 20).forEach(b => console.log(`      - "${b.substring(0, 40)}"`));
    console.log(`   Links: ${lnks.length}`);
    lnks.forEach(l => console.log(`      - "${l.substring(0, 30)}"`));
    
    console.log(`\n📸 Screenshots: ${report.screenshots.length}`);
    console.log(`⚠️ Errors: ${report.errors.length}`);

    fs.writeFileSync('test-output/complete-test-report.json', JSON.stringify(report, null, 2));
    console.log('\n📄 test-output/complete-test-report.json');
    console.log('\n═══════════════════════════════════════════════════════════════════════\n');
}

main();