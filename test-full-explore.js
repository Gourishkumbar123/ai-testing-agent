/**
 * AI-Powered Complete Exploratory Testing
 * VATECH Benefits - All Pages & Flows
 */

const { chromium } = require('playwright');
const fs = require('fs');

const BASE_URL = 'https://benefits.uat.vatechventures.com';
const USERNAME = '8147429806';
const PASSWORD = 'Vatech@123';

const exploration = {
    timestamp: new Date().toISOString(),
    pages: [],
    flows: [],
    elements: { buttons: [], links: [] },
    screenshots: [],
    errors: []
};

async function screenshot(page, name) {
    await page.waitForLoadState('networkidle').catch(() => {});
    const path = `test-output/${name}.png`;
    await page.screenshot({ path, fullPage: true });
    exploration.screenshots.push(path);
    return path;
}

async function explorePage(page, pageName, depth = 0) {
    if (depth > 2) return;
    
    const url = page.url();
    const route = url.split('/').pop() || 'dashboard';
    console.log(`${'  '.repeat(depth)}🔍 [${pageName}] ${route}`);
    
    // Record page
    if (!exploration.pages.find(p => p.url === url)) {
        exploration.pages.push({ name: pageName, url, title: await page.title() });
    }
    
    // Get elements
    const buttons = await page.locator('button').all();
    const links = await page.locator('a[href]').all();
    
    console.log(`${'  '.repeat(depth)}   📊 ${buttons.length} buttons, ${links.length} links`);
    
    // Record buttons
    for (const btn of buttons) {
        const text = await btn.textContent().catch(() => '').then(t => t.trim());
        const visible = await btn.isVisible().catch(() => false);
        if (visible && text) {
            exploration.elements.buttons.push({ text, page: pageName });
        }
    }
    
    // Record links
    for (const link of links) {
        const href = await link.getAttribute('href').catch(() => '');
        const text = await link.textContent().catch(() => '').then(t => t.trim());
        if (text && href) {
            exploration.elements.links.push({ text, href, page: pageName });
        }
    }
    
    // Click buttons
    for (const btn of buttons) {
        try {
            const visible = await btn.isVisible().catch(() => false);
            const disabled = await btn.isDisabled().catch(() => true);
            const text = await btn.textContent().catch(() => '').then(t => t.trim());
            
            if (!visible || disabled || !text || text === 'Back') continue;
            
            const before = page.url();
            await btn.click({ timeout: 3000 });
            await page.waitForTimeout(1500);
            const after = page.url();
            
            if (after !== before) {
                console.log(`${'  '.repeat(depth+1)}   ✅ "${text.substring(0, 25)}" → ${after.split('/').pop()}`);
                exploration.flows.push({ from: before, to: after, trigger: text });
                await explorePage(page, after.split('/').pop(), depth + 1);
                await page.goBack().catch(() => {});
                await page.waitForTimeout(500);
            }
        } catch (e) {}
        buttons.splice(0);
        buttons.push(...await page.locator('button').all());
    }
    
    // Click links
    for (const link of links) {
        try {
            const href = await link.getAttribute('href').catch(() => '');
            const text = await link.textContent().catch(() => '').then(t => t.trim());
            const visible = await link.isVisible().catch(() => false);
            
            if (!visible || !href || href === '#' || href.includes('tel:') || href.includes('mailto:')) continue;
            
            const before = page.url();
            await link.click({ timeout: 3000 });
            await page.waitForTimeout(1500);
            const after = page.url();
            
            if (after !== before) {
                console.log(`${'  '.repeat(depth+1)}   🔗 "${text}" → ${after.split('/').pop()}`);
                exploration.flows.push({ from: before, to: after, trigger: text });
                await explorePage(page, after.split('/').pop(), depth + 1);
                await page.goBack().catch(() => {});
                await page.waitForTimeout(500);
            }
        } catch (e) {}
        links.splice(0);
        links.push(...await page.locator('a[href]').all());
    }
}

async function main() {
    console.log('═══════════════════════════════════════════════════════════════════════');
    console.log('🤖 AI-POWERED EXPLORATORY TESTING - COMPLETE');
    console.log('═══════════════════════════════════════════════════════════════════════');
    console.log(`\n🔗 ${BASE_URL}\n`);

    const startTime = Date.now();
    let browser;

    try {
        browser = await chromium.launch({ headless: true });
        const page = await browser.newPage();
        
        page.on('console', msg => {
            if (msg.type() === 'error') exploration.errors.push(msg.text());
        });

        // 1. Login
        console.log('📋 STEP 1: Login');
        await page.goto(BASE_URL, { waitUntil: 'networkidle' });
        await screenshot(page, '01-login');
        
        // Phone
        const phoneInput = page.locator('input[placeholder*="99"]').first();
        await phoneInput.fill(USERNAME);
        await page.locator('button[type="submit"]').first().click();
        await page.waitForTimeout(3000);
        
        // Password
        const pwdInput = page.locator('input[type="password"]').first();
        await pwdInput.fill(PASSWORD);
        await screenshot(page, '02-password');
        await page.locator('button[type="submit"]').first().click();
        await page.waitForTimeout(5000);
        
        console.log(`   📍 ${page.url().split('/').pop()}`);
        
        // 2. Profile Selection
        if (page.url().includes('multiprofilepage')) {
            console.log('\n📋 STEP 2: Profile Selection');
            await screenshot(page, '03-profiles');
            await page.waitForTimeout(2000);
            
            // Click first profile card using mouse click on bounding box
            const cards = await page.locator('.card, [role="button"]').all();
            console.log(`   Found ${cards.length} cards`);
            
            for (const card of cards) {
                const visible = await card.isVisible().catch(() => false);
                const bbox = await card.boundingBox().catch(() => null);
                
                // Skip tiny elements (like close buttons)
                if (visible && bbox && bbox.width > 100 && bbox.height > 50) {
                    console.log(`   Clicking card at (${bbox.x + bbox.width/2}, ${bbox.y + bbox.height/2}), size: ${bbox.width}x${bbox.height}`);
                    await page.mouse.click(bbox.x + bbox.width/2, bbox.y + bbox.height/2);
                    await page.waitForTimeout(3000);
                    await screenshot(page, '04-after-profile');
                    console.log(`   📍 ${page.url().split('/').pop()}`);
                    break;
                }
            }
        }
        
        // 3. Dashboard
        if (!page.url().includes('login')) {
            console.log('\n📋 STEP 3: Dashboard');
            await screenshot(page, '04-dashboard');
            exploration.pages.push({ name: 'Dashboard', url: page.url(), title: await page.title() });
            console.log(`   ✅ LOGIN SUCCESS: ${await page.title()}`);
            
            // Explore dashboard
            await explorePage(page, 'Dashboard', 0);
            
            // 4. Test ALL Navigation Links
            console.log('\n\n📋 STEP 4: Testing Navigation Links');
            console.log('═══════════════════════════════════════════════════════════════════════');
            
            const navLinks = ['Home', 'Expenses', 'Finances', 'Travel'];
            
            for (const nav of navLinks) {
                const link = page.locator(`a:has-text("${nav}")`).first();
                if (await link.isVisible({ timeout: 2000 }).catch(() => false)) {
                    const href = await link.getAttribute('href').catch(() => '');
                    console.log(`\n🔍 Testing: "${nav}" → ${href}`);
                    await screenshot(page, `nav-${nav.toLowerCase()}`);
                    
                    const before = page.url();
                    await link.click({ timeout: 5000 });
                    await page.waitForTimeout(2000);
                    const after = page.url();
                    
                    if (after !== before) {
                        console.log(`   ✅ ${before.split('/').pop()} → ${after.split('/').pop()}`);
                        exploration.flows.push({ from: before, to: after, trigger: nav });
                        
                        // Explore this page deeply
                        console.log(`   🔍 Exploring ${nav} page...`);
                        await screenshot(page, `${nav.toLowerCase()}-page`);
                        await explorePage(page, nav, 1);
                        
                        await page.goBack().catch(() => {});
                        await page.waitForTimeout(500);
                    } else {
                        console.log(`   ⚠️  Same page`);
                    }
                }
            }
            
            // 5. Explore each section if navigated to different pages
            console.log('\n\n📋 STEP 5: Deep Section Exploration');
            console.log('═══════════════════════════════════════════════════════════════════════');
            
            // Go to Expenses
            console.log('\n🔍 EXPENSES');
            const expenseLink = page.locator('a:has-text("Expenses")').first();
            if (await expenseLink.isVisible().catch(() => false)) {
                await expenseLink.click();
                await page.waitForTimeout(2000);
                await screenshot(page, 'expenses-full');
                
                // Get expense page elements
                const expButtons = await page.locator('button').all();
                const expLinks = await page.locator('a[href]').all();
                console.log(`   📊 ${expButtons.length} buttons, ${expLinks.length} links`);
                
                for (const btn of expButtons) {
                    const text = await btn.textContent().catch(() => '').then(t => t.trim());
                    if (text) console.log(`      🖱️  Button: "${text}"`);
                }
                for (const link of expLinks) {
                    const text = await link.textContent().catch(() => '').then(t => t.trim());
                    const href = await link.getAttribute('href').catch(() => '');
                    if (text) console.log(`      🔗 Link: "${text}" → ${href}`);
                }
                
                // Try clicking buttons
                for (const btn of expButtons) {
                    try {
                        const visible = await btn.isVisible().catch(() => false);
                        const text = await btn.textContent().catch(() => '').then(t => t.trim());
                        if (visible && text && text !== 'Back') {
                            await btn.click({ timeout: 2000 });
                            await page.waitForTimeout(1000);
                            if (page.url() !== page.url()) {
                                console.log(`      ✅ "${text}" → ${page.url().split('/').pop()}`);
                            }
                        }
                    } catch (e) {}
                    expButtons.splice(0);
                    expButtons.push(...await page.locator('button').all());
                }
                
                await page.goBack().catch(() => {});
            }
            
            // Go to Finances
            console.log('\n🔍 FINANCES');
            const financeLink = page.locator('a:has-text("Finances")').first();
            if (await financeLink.isVisible().catch(() => false)) {
                await financeLink.click();
                await page.waitForTimeout(2000);
                await screenshot(page, 'finances-full');
                
                const finButtons = await page.locator('button').all();
                const finLinks = await page.locator('a[href]').all();
                console.log(`   📊 ${finButtons.length} buttons, ${finLinks.length} links`);
                
                for (const btn of finButtons) {
                    const text = await btn.textContent().catch(() => '').then(t => t.trim());
                    if (text) console.log(`      🖱️  Button: "${text}"`);
                }
                for (const link of finLinks) {
                    const text = await link.textContent().catch(() => '').then(t => t.trim());
                    const href = await link.getAttribute('href').catch(() => '');
                    if (text) console.log(`      🔗 Link: "${text}" → ${href}`);
                }
                
                await page.goBack().catch(() => {});
            }
            
            // Go to Travel
            console.log('\n🔍 TRAVEL');
            const travelLink = page.locator('a:has-text("Travel")').first();
            if (await travelLink.isVisible().catch(() => false)) {
                await travelLink.click();
                await page.waitForTimeout(2000);
                await screenshot(page, 'travel-full');
                
                const travButtons = await page.locator('button').all();
                const travLinks = await page.locator('a[href]').all();
                console.log(`   📊 ${travButtons.length} buttons, ${travLinks.length} links`);
                
                for (const btn of travButtons) {
                    const text = await btn.textContent().catch(() => '').then(t => t.trim());
                    if (text) console.log(`      🖱️  Button: "${text}"`);
                }
                for (const link of travLinks) {
                    const text = await link.textContent().catch(() => '').then(t => t.trim());
                    const href = await link.getAttribute('href').catch(() => '');
                    if (text) console.log(`      🔗 Link: "${text}" → ${href}`);
                }
                
                await page.goBack().catch(() => {});
            }
        }

        // 6. Responsive
        console.log('\n\n📋 STEP 6: Responsive Testing');
        for (const [w, h, n] of [[1920, 1080, 'desktop'], [768, 1024, 'tablet'], [375, 667, 'mobile']]) {
            await page.setViewportSize({ width: w, height: h });
            await page.waitForTimeout(300);
            await screenshot(page, `responsive-${n}`);
            console.log(`   ✅ ${n}`);
        }

    } catch (e) {
        console.error('\n❌ Error:', e.message);
        exploration.errors.push(e.message);
    } finally {
        if (browser) await browser.close();
    }

    const duration = ((Date.now() - startTime) / 1000).toFixed(1);

    // Report
    console.log('\n═══════════════════════════════════════════════════════════════════════');
    console.log('📊 COMPLETE EXPLORATORY TESTING REPORT');
    console.log('═══════════════════════════════════════════════════════════════════════');
    
    console.log(`\n⏱️  Duration: ${duration}s`);
    console.log(`\n📄 Pages Explored: ${exploration.pages.length}`);
    exploration.pages.forEach((p, i) => console.log(`   ${i+1}. ${p.name} (${p.url.split('/').pop()})`));
    
    console.log(`\n🔀 Flows Discovered: ${exploration.flows.length}`);
    exploration.flows.forEach((f, i) => {
        const from = f.from?.split('/').pop() || '';
        const to = f.to?.split('/').pop() || '';
        console.log(`   ${i+1}. ${from} → ${to} ("${f.trigger}")`);
    });
    
    console.log(`\n📊 Elements Found:`);
    const btns = [...new Set(exploration.elements.buttons.map(b => b.text).filter(t => t))];
    const lnks = [...new Set(exploration.elements.links.map(l => l.text).filter(t => t))];
    console.log(`   Buttons: ${btns.length}`);
    btns.forEach(b => console.log(`      - "${b}"`));
    console.log(`   Links: ${lnks.length}`);
    lnks.forEach(l => console.log(`      - "${l}"`));
    
    console.log(`\n📸 Screenshots: ${exploration.screenshots.length}`);
    console.log(`⚠️ Errors: ${exploration.errors.length}`);
    exploration.errors.slice(0, 5).forEach(e => console.log(`   - ${e}`));

    fs.writeFileSync('test-output/complete-exploration-report.json', JSON.stringify(exploration, null, 2));
    console.log('\n📄 test-output/complete-exploration-report.json');
    
    console.log('\n═══════════════════════════════════════════════════════════════════════\n');
}

main();