/**
 * AI-Powered Exploratory Testing for VATECH Benefits
 * Click ALL navigation links and explore every page!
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
    elements: { buttons: [], links: [], inputs: [] },
    screenshots: [],
    bugs: [],
    insights: []
};

async function screenshot(page, name) {
    await page.waitForLoadState('networkidle').catch(() => {});
    const path = `test-output/explore-${name}.png`;
    await page.screenshot({ path, fullPage: true });
    exploration.screenshots.push(path);
    return path;
}

async function explorePage(page, pageName, depth = 0, maxDepth = 3) {
    if (depth > maxDepth) return;
    
    const url = page.url();
    const route = url.split('/').pop() || 'root';
    console.log(`${'  '.repeat(depth)}🔍 [${pageName}] ${route}`);
    
    // Record page
    if (!exploration.pages.find(p => p.url === url)) {
        exploration.pages.push({
            name: pageName,
            url: url,
            title: await page.title(),
            timestamp: new Date().toISOString()
        });
    }
    
    // Get all elements
    const buttons = await page.locator('button').all();
    const links = await page.locator('a[href]').all();
    const inputs = await page.locator('input, textarea, select').all();
    const forms = await page.locator('form').all();
    
    console.log(`${'  '.repeat(depth)}   📊 Elements: ${buttons.length} buttons, ${links.length} links, ${inputs.length} inputs`);
    
    // Record elements
    for (const btn of buttons) {
        const text = await btn.textContent().catch(() => '').then(t => t.trim());
        const visible = await btn.isVisible().catch(() => false);
        const disabled = await btn.isDisabled().catch(() => true);
        if (visible && text) {
            exploration.elements.buttons.push({ text, page: pageName, url });
        }
    }
    
    for (const link of links) {
        const href = await link.getAttribute('href').catch(() => '');
        const text = await link.textContent().catch(() => '').then(t => t.trim());
        if (text && href) {
            exploration.elements.links.push({ text, href, page: pageName, url });
        }
    }
    
    for (const input of inputs) {
        const type = await input.getAttribute('type').catch(() => 'text');
        const placeholder = await input.getAttribute('placeholder').catch(() => '');
        const visible = await input.isVisible().catch(() => false);
        exploration.elements.inputs.push({ type, placeholder, page: pageName, visible });
    }
    
    // Test ALL buttons
    console.log(`${'  '.repeat(depth)}   🖱️  Testing buttons...`);
    for (let i = 0; i < buttons.length; i++) {
        const btn = buttons[i];
        try {
            const visible = await btn.isVisible().catch(() => false);
            const disabled = await btn.isDisabled().catch(() => true);
            const text = await btn.textContent().catch(() => '').then(t => t.trim());
            
            if (!visible || disabled || !text) continue;
            
            const beforeUrl = page.url();
            await btn.click({ timeout: 3000 });
            await page.waitForTimeout(1500);
            const afterUrl = page.url();
            
            if (afterUrl !== beforeUrl) {
                const newRoute = afterUrl.split('/').pop();
                console.log(`${'  '.repeat(depth+1)}   ✅ "${text.substring(0, 30)}" → ${newRoute}`);
                exploration.flows.push({ from: beforeUrl, to: afterUrl, trigger: text, type: 'button' });
                
                // Recurse into new page
                await explorePage(page, newRoute, depth + 1, maxDepth);
                
                // Return
                await page.goBack().catch(() => {});
                await page.waitForTimeout(800);
            } else {
                console.log(`${'  '.repeat(depth+1)}   ✅ "${text.substring(0, 30)}" (action)`);
            }
        } catch (e) {
            console.log(`${'  '.repeat(depth+1)}   ⚠️  "${(await buttons[i]?.textContent().catch(() => '')).trim().substring(0, 20)}": ${e.message.substring(0, 30)}`);
        }
        buttons.splice(0);
        buttons.push(...await page.locator('button').all());
    }
    
    // Test ALL links
    console.log(`${'  '.repeat(depth)}   🔗 Testing links...`);
    for (let i = 0; i < links.length; i++) {
        const link = links[i];
        try {
            const href = await link.getAttribute('href').catch(() => '');
            const text = await link.textContent().catch(() => '').then(t => t.trim());
            const visible = await link.isVisible().catch(() => false);
            
            if (!visible || !href || href === '#' || href.startsWith('javascript:') || href.startsWith('tel:') || href.startsWith('mailto:')) {
                continue;
            }
            
            const beforeUrl = page.url();
            await link.click({ timeout: 3000 });
            await page.waitForTimeout(1500);
            const afterUrl = page.url();
            
            if (afterUrl !== beforeUrl) {
                const newRoute = afterUrl.split('/').pop();
                console.log(`${'  '.repeat(depth+1)}   ✅ "${text.substring(0, 25)}" → ${newRoute}`);
                exploration.flows.push({ from: beforeUrl, to: afterUrl, trigger: text, type: 'link' });
                
                // Recurse
                await explorePage(page, newRoute, depth + 1, maxDepth);
                
                await page.goBack().catch(() => {});
                await page.waitForTimeout(800);
            }
        } catch (e) {
            // Skip
        }
        links.splice(0);
        links.push(...await page.locator('a[href]').all());
    }
    
    // Test form submissions
    if (forms.length > 0) {
        console.log(`${'  '.repeat(depth)}   📝 Testing forms...`);
        for (const form of forms) {
            try {
                const inputs = await form.locator('input:not([readonly]):not([type="hidden"])').all();
                for (const input of inputs) {
                    const type = await input.getAttribute('type').catch(() => 'text');
                    const placeholder = await input.getAttribute('placeholder').catch(() => '');
                    const visible = await input.isVisible().catch(() => false);
                    if (!visible) continue;
                    
                    let value = 'Test';
                    if (type === 'email') value = 'test@test.com';
                    else if (type === 'tel') value = '1234567890';
                    else if (type === 'password') value = 'TestPass1!';
                    
                    await input.fill(value).catch(() => {});
                }
                
                // Try submit
                const submitBtn = await form.locator('button[type="submit"], input[type="submit"]').first();
                if (await submitBtn?.isVisible().catch(() => false)) {
                    await submitBtn.click().catch(() => {});
                    await page.waitForTimeout(2000);
                }
            } catch (e) {}
        }
    }
}

async function main() {
    console.log('═══════════════════════════════════════════════════════════════════════');
    console.log('🤖 AI-POWERED EXPLORATORY TESTING');
    console.log('🤖 VATECH Benefits - Deep Navigation & Flow Testing');
    console.log('═══════════════════════════════════════════════════════════════════════');
    console.log(`\n🔗 ${BASE_URL}`);
    console.log(`👤 ${USERNAME}\n`);

    const startTime = Date.now();
    let browser;

    try {
        browser = await chromium.launch({ headless: true });
        const page = await browser.newPage();
        
        page.on('console', msg => {
            if (msg.type() === 'error') {
                exploration.bugs.push({ type: 'console', message: msg.text(), url: page.url() });
            }
        });
        
        page.on('response', resp => {
            if (resp.status() >= 400) {
                exploration.bugs.push({ type: 'network', status: resp.status(), url: resp.url() });
            }
        });

        // 1. Login
        console.log('📋 STEP 1: Logging In');
        await page.goto(BASE_URL, { waitUntil: 'networkidle' });
        await screenshot(page, '01-login');
        
        // Enter credentials
        const phoneInput = page.locator('input[type="text"]:not([readonly])').last();
        await phoneInput.fill(USERNAME);
        await page.locator('button[type="submit"]').first().click();
        await page.waitForTimeout(3000);
        
        const pwdInput = page.locator('input[type="password"]').first();
        if (await pwdInput.isVisible().catch(() => false)) {
            await pwdInput.fill(PASSWORD);
            await screenshot(page, '02-password');
            await page.locator('button[type="submit"]').first().click();
            await page.waitForTimeout(5000);
        }
        
        const url = page.url();
        console.log(`📍 After login: ${url.split('/').pop()}`);
        
        // Handle profile selection
        if (url.includes('multiprofilepage')) {
            console.log('\n📋 Profile selection...');
            await screenshot(page, '03-profiles');
            
            // Wait for profile cards to load
            await page.waitForTimeout(2000);
            
            // Find profile cards - try various selectors
            const profileCards = await page.locator('.card, [role="button"], button, .profile-option').all();
            console.log(`   Found ${profileCards.length} profile options`);
            
            // Click the first visible profile (skip Back button)
            for (const card of profileCards) {
                const visible = await card.isVisible().catch(() => false);
                const text = await card.textContent().catch(() => '').then(t => t.trim());
                // Skip Back button and empty buttons
                if (visible && text && text !== 'Back' && text !== '' && text.length > 2) {
                    console.log(`   Selecting: "${text.substring(0, 50)}"`);
                    await card.click({ timeout: 5000 });
                    await page.waitForTimeout(3000);
                    break;
                }
            }
            
            // Check if we're on the dashboard now
            console.log(`   Current URL: ${page.url().split('/').pop()}`);
        }
        
        // 2. Dashboard
        if (!page.url().includes('login')) {
            console.log('\n📋 STEP 2: Dashboard Exploration');
            await screenshot(page, '04-dashboard');
            exploration.pages.push({ name: 'Dashboard', url: page.url(), title: await page.title() });
            console.log(`✅ LOGIN SUCCESS: ${await page.title()}`);
            
            // 3. Deep exploration
            console.log('\n📋 STEP 3: Deep Exploratory Testing');
            console.log('═══════════════════════════════════════════════════════════════');
            await explorePage(page, 'Dashboard', 0, 3);
            
            // 4. Specific navigation testing
            console.log('\n\n📋 STEP 4: Testing Navigation Links');
            console.log('═══════════════════════════════════════════════════════════════');
            
            // Go back to dashboard
            await page.goto(url.includes('login') ? BASE_URL : url, { waitUntil: 'networkidle' }).catch(() => {});
            
            // Find and click specific links
            const navLinks = ['Expenses', 'Finances', 'Travel', 'Home'];
            for (const navText of navLinks) {
                try {
                    const link = page.locator(`a:has-text("${navText}"), button:has-text("${navText}")`).first();
                    if (await link.isVisible({ timeout: 2000 }).catch(() => false)) {
                        console.log(`\n🔍 Testing: "${navText}"`);
                        await screenshot(page, `nav-${navText.toLowerCase()}`);
                        
                        const beforeUrl = page.url();
                        await link.click({ timeout: 5000 });
                        await page.waitForTimeout(2000);
                        const afterUrl = page.url();
                        
                        console.log(`   From: ${beforeUrl.split('/').pop()}`);
                        console.log(`   To: ${afterUrl.split('/').pop()}`);
                        
                        if (afterUrl !== beforeUrl) {
                            exploration.flows.push({ from: beforeUrl, to: afterUrl, trigger: navText, type: 'nav_link' });
                            
                            // Explore this page deeply
                            console.log(`   🔍 Exploring "${navText}" page...`);
                            await explorePage(page, navText, 1, 2);
                            
                            await page.goBack().catch(() => {});
                            await page.waitForTimeout(500);
                        }
                    } else {
                        console.log(`   ⏭️  Not visible: "${navText}"`);
                    }
                } catch (e) {
                    console.log(`   ❌ Error: ${e.message.substring(0, 50)}`);
                }
            }
        }

        // 5. Responsive
        console.log('\n\n📋 STEP 5: Responsive Testing');
        for (const [w, h, name] of [[1920, 1080, 'desktop'], [768, 1024, 'tablet'], [375, 667, 'mobile']]) {
            await page.setViewportSize({ width: w, height: h });
            await page.waitForTimeout(300);
            await screenshot(page, `responsive-${name}`);
            console.log(`   ✅ ${name} (${w}x${h})`);
        }

    } catch (e) {
        console.error('\n❌ Error:', e.message);
        exploration.bugs.push({ type: 'fatal', message: e.message });
    } finally {
        if (browser) await browser.close();
    }

    const duration = ((Date.now() - startTime) / 1000).toFixed(1);

    // Generate Report
    console.log('\n═══════════════════════════════════════════════════════════════════════');
    console.log('📊 EXPLORATORY TESTING REPORT');
    console.log('═══════════════════════════════════════════════════════════════════════');
    
    console.log(`\n⏱️  Duration: ${duration}s`);
    console.log(`📄 Pages Explored: ${exploration.pages.length}`);
    exploration.pages.forEach((p, i) => {
        console.log(`   ${i+1}. ${p.name} - ${p.url.split('/').pop()}`);
    });
    
    console.log(`\n🔀 Flows Discovered: ${exploration.flows.length}`);
    exploration.flows.forEach((f, i) => {
        const from = f.from?.split('/').pop() || 'unknown';
        const to = f.to?.split('/').pop() || 'unknown';
        console.log(`   ${i+1}. ${from} → ${to} ("${f.trigger}")`);
    });
    
    console.log(`\n📊 Element Inventory:`);
    const uniqueButtons = [...new Set(exploration.elements.buttons.map(b => b.text).filter(t => t))];
    const uniqueLinks = [...new Set(exploration.elements.links.map(l => l.text).filter(t => t))];
    console.log(`   Buttons: ${uniqueButtons.length}`);
    uniqueButtons.slice(0, 20).forEach(b => console.log(`      - "${b.substring(0, 40)}"`));
    console.log(`   Links: ${uniqueLinks.length}`);
    uniqueLinks.forEach(l => console.log(`      - "${l.substring(0, 30)}"`));
    
    console.log(`\n📸 Screenshots: ${exploration.screenshots.length}`);
    
    console.log(`\n⚠️  Bugs/Issues Found: ${exploration.bugs.length}`);
    exploration.bugs.slice(0, 10).forEach(b => console.log(`   - [${b.type}] ${b.message || b.status || 'N/A'}`));
    
    // Insights
    console.log(`\n💡 Insights:`);
    if (uniqueLinks.includes('Expenses')) console.log(`   - Expenses module exists`);
    if (uniqueLinks.includes('Finances')) console.log(`   - Finances module exists`);
    if (uniqueLinks.includes('Travel')) console.log(`   - Travel module exists`);
    console.log(`   - Total pages tested: ${exploration.pages.length}`);
    console.log(`   - Total flows discovered: ${exploration.flows.length}`);

    fs.writeFileSync('test-output/exploratory-report.json', JSON.stringify(exploration, null, 2));
    console.log('\n📄 Full report: test-output/exploratory-report.json');
    
    console.log('\n═══════════════════════════════════════════════════════════════════════\n');
}

main();
