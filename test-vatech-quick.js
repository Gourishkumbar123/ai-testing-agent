/**
 * Quick AI-Powered Exploration Test for VATECH Benefits
 * Rapidly explores all elements and records flows
 */

const { chromium } = require('playwright');
const fs = require('fs');

const BASE_URL = 'https://benefits.uat.vatechventures.com';

const results = {
    timestamp: new Date().toISOString(),
    url: BASE_URL,
    pages: [],
    flows: [],
    elements: { links: [], buttons: [], inputs: [] },
    errors: []
};

async function quickExplore(page) {
    const url = page.url();
    console.log(`\n🔍 Exploring: ${url}\n`);
    
    // Get all elements
    const links = await page.locator('a[href]').all();
    const buttons = await page.locator('button, [role="button"]').all();
    const inputs = await page.locator('input:not([type="hidden"])').all();
    
    console.log(`📊 Found: ${links.length} links, ${buttons.length} buttons, ${inputs.length} inputs`);
    
    // Record elements
    for (const link of links) {
        const href = await link.getAttribute('href').catch(() => '');
        const text = await link.textContent().catch(() => '').then(t => t.trim());
        results.elements.links.push({ text, href, url });
    }
    
    for (const btn of buttons) {
        const text = await btn.textContent().catch(() => '').then(t => t.trim());
        const type = await btn.getAttribute('type').catch(() => 'button');
        const disabled = await btn.isDisabled().catch(() => true);
        const visible = await btn.isVisible().catch(() => false);
        results.elements.buttons.push({ text, type, disabled, visible, url });
    }
    
    for (const input of inputs) {
        const type = await input.getAttribute('type').catch(() => 'text');
        const name = await input.getAttribute('name').catch(() => '');
        const placeholder = await input.getAttribute('placeholder').catch(() => '');
        const readonly = await input.getAttribute('readonly').catch(() => null);
        results.elements.inputs.push({ type, name, placeholder, readonly, url });
    }
    
    // Click ALL visible buttons
    console.log('\n🖱️  Clicking buttons:');
    let clickedCount = 0;
    for (let i = 0; i < buttons.length; i++) {
        const btn = buttons[i];
        try {
            const visible = await btn.isVisible().catch(() => false);
            const disabled = await btn.isDisabled().catch(() => true);
            const text = await btn.textContent().catch(() => '').then(t => t.trim());
            
            if (!visible || disabled) {
                console.log(`   [${i+1}] ⏭️  Skipped: "${text.substring(0, 30)}" (${disabled ? 'disabled' : 'hidden'})`);
                continue;
            }
            
            const beforeUrl = page.url();
            await btn.click({ timeout: 2000 });
            await page.waitForTimeout(500);
            const afterUrl = page.url();
            
            if (afterUrl !== beforeUrl) {
                console.log(`   [${i+1}] ✅ Navigated: "${text.substring(0, 25)}" → ${afterUrl.split('/').pop()}`);
                results.flows.push({ type: 'button_click', from: beforeUrl, to: afterUrl, element: text });
                await page.goBack().catch(() => {});
                await page.waitForTimeout(300);
            } else {
                console.log(`   [${i+1}] ✅ Action: "${text.substring(0, 25)}"`);
            }
            clickedCount++;
        } catch (e) {
            console.log(`   [${i+1}] ⚠️  Error: ${e.message.substring(0, 50)}`);
        }
        buttons = await page.locator('button, [role="button"]').all();
    }
    
    // Click ALL links
    console.log('\n🔗 Clicking links:');
    for (let i = 0; i < links.length; i++) {
        const link = links[i];
        try {
            const href = await link.getAttribute('href').catch(() => '');
            const text = await link.textContent().catch(() => '').then(t => t.trim());
            const visible = await link.isVisible().catch(() => false);
            
            if (!visible || !href || href === '#' || href.startsWith('javascript')) {
                continue;
            }
            
            const beforeUrl = page.url();
            await link.click({ timeout: 2000 });
            await page.waitForTimeout(500);
            const afterUrl = page.url();
            
            if (afterUrl !== beforeUrl) {
                console.log(`   [${i+1}] ✅ Link: "${text.substring(0, 25)}" → ${afterUrl.split('/').pop()}`);
                results.flows.push({ type: 'link_click', from: beforeUrl, to: afterUrl, element: text });
                await page.goBack().catch(() => {});
                await page.waitForTimeout(300);
            }
        } catch (e) {
            // Skip
        }
        links = await page.locator('a[href]').all();
    }
    
    results.pages.push({ url, title: await page.title(), timestamp: new Date().toISOString() });
}

async function runTest() {
    console.log('═══════════════════════════════════════════════════════════════');
    console.log('🤖 AI-POWERED RAPID EXPLORATION TEST');
    console.log('═══════════════════════════════════════════════════════════════');
    console.log(`\n🔗 Target: ${BASE_URL}\n`);

    let browser;
    try {
        browser = await chromium.launch({ headless: true });
        const page = await browser.newPage();
        
        // Track errors
        page.on('console', msg => {
            if (msg.type() === 'error') {
                results.errors.push({ type: 'console', message: msg.text() });
            }
        });

        // Load page
        await page.goto(BASE_URL, { waitUntil: 'networkidle', timeout: 30000 });
        await page.screenshot({ path: 'test-output/explore-1-login.png', fullPage: true });
        console.log('✅ Login page loaded\n');

        // Step 1: Explore login page
        await quickExplore(page);
        
        // Step 2: Try login flow
        console.log('\n📋 Testing Login Flow:');
        const usernameInput = page.locator('input:not([readonly]):not([type="hidden"])').first();
        if (await usernameInput.isVisible().catch(() => false)) {
            await usernameInput.fill('9876543210');
            console.log('✅ Entered username');
            
            await page.locator('button[type="submit"]').first().click();
            await page.waitForTimeout(2000);
            await page.screenshot({ path: 'test-output/explore-2-after-username.png', fullPage: true });
            
            const passwordInput = page.locator('input[type="password"]').first();
            if (await passwordInput.isVisible().catch(() => false)) {
                await passwordInput.fill('TestPass123');
                console.log('✅ Entered password');
                
                await page.locator('button[type="submit"]').first().click();
                await page.waitForTimeout(3000);
                await page.screenshot({ path: 'test-output/explore-3-after-login.png', fullPage: true });
                
                const currentUrl = page.url();
                console.log(`📍 Current URL: ${currentUrl}`);
                
                if (!currentUrl.includes('login')) {
                    console.log('✅ LOGIN SUCCESS!');
                    results.flows.push({ type: 'login_success', from: BASE_URL, to: currentUrl });
                    
                    // Explore dashboard
                    await quickExplore(page);
                } else {
                    console.log('⚠️ Login may have failed');
                }
            }
        }

        // Network analysis
        console.log('\n📊 Network Analysis:');
        const responses = [];
        page.on('response', r => responses.push({ url: r.url(), status: r.status() }));
        await page.reload();
        const failed = responses.filter(r => r.status >= 400);
        console.log(`   Total responses: ${responses.length}`);
        console.log(`   Failed (400+): ${failed.length}`);
        if (failed.length > 0) {
            failed.slice(0, 3).forEach(r => console.log(`   - ${r.status}: ${r.url.split('/').pop()}`));
        }

        // Final screenshot
        await page.goto(BASE_URL, { waitUntil: 'networkidle' });
        await page.screenshot({ path: 'test-output/explore-final.png', fullPage: true });

    } catch (e) {
        console.error('❌ Error:', e.message);
        results.errors.push({ type: 'fatal', message: e.message });
    } finally {
        if (browser) await browser.close();
    }

    // Generate Report
    console.log('\n═══════════════════════════════════════════════════════════════');
    console.log('📊 EXPLORATION REPORT');
    console.log('═══════════════════════════════════════════════════════════════');
    
    console.log(`\n📄 Pages Visited: ${results.pages.length}`);
    results.pages.forEach(p => console.log(`   - ${p.url.split('/').pop()}: "${p.title}"`));
    
    console.log(`\n🔀 Flows Discovered: ${results.flows.length}`);
    results.flows.forEach((f, i) => {
        if (f.type === 'button_click' || f.type === 'link_click') {
            console.log(`   ${i+1}. ${f.type}: ${f.from.split('/').pop()} → ${f.to.split('/').pop()} ("${f.element}")`);
        } else {
            console.log(`   ${i+1}. ${f.type}`);
        }
    });
    
    console.log(`\n📊 Elements Found:`);
    console.log(`   Links: ${results.elements.links.length}`);
    console.log(`   Buttons: ${results.elements.buttons.length}`);
    console.log(`   Inputs: ${results.elements.inputs.length}`);
    
    console.log(`\n⚠️ Errors: ${results.errors.length}`);
    results.errors.slice(0, 5).forEach(e => console.log(`   - ${e.message?.substring(0, 60) || e.type}`));

    // Save
    fs.writeFileSync('test-output/exploration-results.json', JSON.stringify(results, null, 2));
    console.log('\n📄 Saved: test-output/exploration-results.json');
    
    console.log('\n═══════════════════════════════════════════════════════════════\n');
}

runTest();
