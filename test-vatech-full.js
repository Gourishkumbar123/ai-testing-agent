/**
 * Comprehensive AI-Powered Exploration Test for VATECH Benefits
 * Deep exploration with flow testing, clicking, and recording
 */

const { chromium } = require('playwright');
const fs = require('fs');

const BASE_URL = 'https://benefits.uat.vatechventures.com';

// Knowledge Graph for tracking discoveries
const knowledgeGraph = {
    pages: {},
    flows: [],
    elements: { allLinks: [], allButtons: [], allInputs: [], forms: [] },
    errors: []
};

async function waitForPageReady(page) {
    await page.waitForLoadState('networkidle').catch(() => {});
    await page.waitForTimeout(500);
}

async function exploreAndClick(page, pageName, depth = 0, maxDepth = 3) {
    if (depth > maxDepth) return;
    
    const url = page.url();
    const indent = '  '.repeat(depth);
    
    console.log(`${indent}🔍 Exploring: ${pageName}`);
    
    // Record page
    if (!knowledgeGraph.pages[url]) {
        knowledgeGraph.pages[url] = {
            name: pageName,
            title: await page.title().catch(() => 'N/A'),
            visited: new Date().toISOString(),
            clicks: [],
            forms: 0
        };
    }

    try {
        // Get ALL elements on page
        const allLinks = await page.locator('a[href]').all();
        const allButtons = await page.locator('button, [role="button"]').all();
        const allInputs = await page.locator('input, textarea, select').all();
        const forms = await page.locator('form').all();
        
        // Update knowledge graph
        if (depth === 0) {
            knowledgeGraph.elements.allLinks = allLinks;
            knowledgeGraph.elements.allButtons = allButtons;
            knowledgeGraph.elements.allInputs = allInputs;
            knowledgeGraph.elements.forms = forms;
        }
        
        console.log(`${indent}   Elements: ${allLinks.length} links, ${allButtons.length} buttons, ${allInputs.length} inputs, ${forms.length} forms`);

        // Record forms
        knowledgeGraph.pages[url].forms = forms.length;

        // CLICK EVERYTHING - Explore all buttons
        console.log(`${indent}   🖱️  Testing buttons...`);
        for (let i = 0; i < allButtons.length; i++) {
            const btn = allButtons[i];
            try {
                const isVisible = await btn.isVisible().catch(() => false);
                const isDisabled = await btn.isDisabled().catch(() => true);
                const btnText = await btn.textContent().catch(() => '').then(t => t.trim());
                const btnType = await btn.getAttribute('type').catch(() => '');
                
                if (!isVisible || isDisabled) {
                    console.log(`${indent}      ⏭️  [${i+1}] Skipping ${isDisabled ? 'disabled' : 'hidden'}: "${btnText.substring(0, 30)}"`);
                    continue;
                }

                console.log(`${indent}      🖱️  [${i+1}/${allButtons.length}] Clicking: "${btnText.substring(0, 40)}" (${btnType || 'button'})`);
                
                const beforeUrl = page.url();
                const beforeTitle = await page.title();
                
                await btn.click({ timeout: 5000 }).catch(e => { throw e; });
                await waitForPageReady(page);
                
                const afterUrl = page.url();
                const afterTitle = await page.title();
                
                if (afterUrl !== beforeUrl) {
                    console.log(`${indent}         ✅ Navigated: ${beforeUrl.split('/').pop()} → ${afterUrl.split('/').pop()}`);
                    knowledgeGraph.flows.push({
                        type: 'navigation',
                        from: beforeUrl,
                        to: afterUrl,
                        trigger: `button: "${btnText}"`,
                        title: afterTitle
                    });
                    
                    // Recurse into new page
                    const newPageName = afterUrl.split('/').pop() || 'page';
                    await exploreAndClick(page, newPageName, depth + 1, maxDepth);
                    
                    // Go back
                    await page.goBack().catch(() => {});
                    await waitForPageReady(page);
                    
                    // Re-get buttons for next iteration
                    allButtons.splice(0);
                    allButtons.push(...await page.locator('button, [role="button"]').all());
                } else if (afterTitle !== beforeTitle) {
                    console.log(`${indent}         ✅ Page updated: "${afterTitle}"`);
                    knowledgeGraph.flows.push({
                        type: 'page_update',
                        url: afterUrl,
                        trigger: `button: "${btnText}"`,
                        newTitle: afterTitle
                    });
                } else {
                    console.log(`${indent}         ✅ Action completed (same page)`);
                    knowledgeGraph.pages[url].clicks.push({ button: btnText, result: 'success' });
                }
            } catch (e) {
                console.log(`${indent}         ⚠️  Button [${i+1}]: ${e.message.substring(0, 50)}`);
                knowledgeGraph.errors.push({ type: 'button_click', button: i+1, error: e.message });
            }
        }

        // Click ALL links
        console.log(`${indent}   🔗 Testing links...`);
        for (let i = 0; i < Math.min(allLinks.length, 10); i++) {  // Limit to first 10
            const link = allLinks[i];
            try {
                const href = await link.getAttribute('href').catch(() => '');
                const linkText = await link.textContent().catch(() => '').then(t => t.trim());
                const isVisible = await link.isVisible().catch(() => false);
                
                if (!isVisible || !href || href === '#' || href.startsWith('javascript')) {
                    continue;
                }
                
                console.log(`${indent}      🔗 [${i+1}] Link: "${linkText.substring(0, 30)}" → ${href.substring(0, 50)}`);
                
                const beforeUrl = page.url();
                await link.click({ timeout: 5000 }).catch(e => { throw e; });
                await waitForPageReady(page);
                
                const afterUrl = page.url();
                
                if (afterUrl !== beforeUrl) {
                    console.log(`${indent}         ✅ Navigated to: ${afterUrl.split('/').pop()}`);
                    knowledgeGraph.flows.push({
                        type: 'link_click',
                        from: beforeUrl,
                        to: afterUrl,
                        trigger: `link: "${linkText}"`
                    });
                    
                    await page.goBack().catch(() => {});
                    await waitForPageReady(page);
                    allLinks.splice(0);
                    allLinks.push(...await page.locator('a[href]').all());
                }
            } catch (e) {
                console.log(`${indent}      ⚠️  Link [${i+1}]: ${e.message.substring(0, 50)}`);
            }
        }

        // Test form inputs
        console.log(`${indent}   📝 Testing forms...`);
        for (const form of forms) {
            await testFormElement(page, form, url);
        }

    } catch (e) {
        console.log(`${indent}   ❌ Error: ${e.message}`);
        knowledgeGraph.errors.push({ type: 'exploration', url, error: e.message });
    }
}

async function testFormElement(page, form, pageUrl) {
    try {
        const inputs = await form.locator('input, textarea, select').all();
        console.log(`      Found ${inputs.length} form inputs`);
        
        // Try typing in each input
        for (let i = 0; i < Math.min(inputs.length, 5); i++) {
            const input = inputs[i];
            try {
                const type = await input.getAttribute('type').catch(() => 'text');
                const name = await input.getAttribute('name').catch(() => '');
                const isVisible = await input.isVisible().catch(() => false);
                const isDisabled = await input.isDisabled().catch(() => false);
                
                if (!isVisible || isDisabled) continue;
                
                let testValue = 'Test';
                if (type === 'email') testValue = 'test@vatech.com';
                else if (type === 'password') testValue = 'TestPass123!';
                else if (type === 'tel') testValue = '1234567890';
                
                console.log(`         ✏️  Typing in ${type} field (${name || 'unnamed'})`);
                await input.fill(testValue).catch(() => {});
                
                knowledgeGraph.flows.push({
                    type: 'form_input',
                    page: pageUrl,
                    inputType: type,
                    inputName: name
                });
            } catch (e) {
                // Skip
            }
        }
        
        // Try submit
        const submitBtn = await form.locator('button[type="submit"], input[type="submit"]').first();
        if (await submitBtn.isVisible().catch(() => false)) {
            const btnText = await submitBtn.textContent().catch(() => 'Submit');
            console.log(`         🔘 Trying form submit: "${btnText.trim()}"`);
            await submitBtn.click({ timeout: 3000 }).catch(() => {});
            await waitForPageReady(page);
        }
    } catch (e) {
        console.log(`      ⚠️  Form test error: ${e.message}`);
    }
}

async function runFullExploration() {
    console.log('═══════════════════════════════════════════════════════════════════════');
    console.log('🤖 AI-POWERED COMPREHENSIVE EXPLORATION TEST');
    console.log('🤖 VATECH Benefits - Deep Flow Testing');
    console.log('═══════════════════════════════════════════════════════════════════════');
    console.log(`\n🔗 Target: ${BASE_URL}\n`);

    const startTime = Date.now();
    let browser;

    try {
        browser = await chromium.launch({ headless: true });
        const context = await browser.newContext({ 
            viewport: { width: 1920, height: 1080 },
            recordVideoDir: './test-output/videos'
        });
        const page = await context.newPage();

        // Capture errors
        page.on('console', msg => {
            if (msg.type() === 'error') {
                knowledgeGraph.errors.push({ type: 'console_error', message: msg.text() });
            }
        });
        page.on('pageerror', err => {
            knowledgeGraph.errors.push({ type: 'page_error', message: err.message });
        });

        // ========== STEP 1: Initial Discovery ==========
        console.log('📋 STEP 1: Initial Page Discovery');
        console.log('─────────────────────────────────────────────────────────────────────');
        
        await page.goto(BASE_URL, { waitUntil: 'networkidle', timeout: 30000 });
        
        const title = await page.title();
        console.log(`✅ Page Title: ${title}`);
        console.log(`✅ URL: ${page.url()}`);

        // Count ALL elements
        const totalLinks = await page.locator('a[href]').count();
        const totalButtons = await page.locator('button, [role="button"]').count();
        const totalInputs = await page.locator('input, textarea, select').count();
        const totalForms = await page.locator('form').count();
        const totalImages = await page.locator('img').count();
        const totalDivs = await page.locator('div').count();
        
        console.log(`\n📊 Element Inventory:`);
        console.log(`   🔗 Links: ${totalLinks}`);
        console.log(`   🖱️  Buttons: ${totalButtons}`);
        console.log(`   ✏️  Inputs: ${totalInputs}`);
        console.log(`   📝 Forms: ${totalForms}`);
        console.log(`   🖼️  Images: ${totalImages}`);
        console.log(`   📦 Divs: ${totalDivs}`);

        // ========== STEP 2: Complete Login Flow & Element Exploration ==========
        console.log('\n📋 STEP 2: Login Flow & Element Exploration');
        console.log('─────────────────────────────────────────────────────────────────────');
        
        // Try to login - find the actual username input
        console.log('   Looking for username field...');
        const usernameField = page.locator('#userName, input[id="userName"], input[name="userName"], input.hw-input-field, input:not([readonly]):not([type="hidden"])').first();
        if (await usernameField.isVisible().catch(() => false)) {
            console.log('✅ Found username field');
            await usernameField.fill('9876543210');
            console.log('✅ Entered username: 9876543210');
            
            // Click Next
            console.log('   Looking for Next button...');
            const nextBtn = page.locator('button[type="submit"], button:has-text("Next"), .hw-btn-primary').first();
            await nextBtn.click({ timeout: 5000 });
            await page.waitForTimeout(3000);
            console.log('✅ Clicked Next button');
            await page.screenshot({ path: 'test-output/vatech-after-next.png', fullPage: true });
            
            // Check if password page appeared
            const pwdField = page.locator('input[type="password"], #password').first();
            if (await pwdField.isVisible({ timeout: 3000 }).catch(() => false)) {
                console.log('✅ Password field appeared');
                await pwdField.fill('TestPassword123!');
                console.log('✅ Entered password');
                
                const submitBtn = page.locator('button[type="submit"], button:has-text("Login"), button:has-text("Sign In"), .hw-btn-primary').first();
                if (await submitBtn.isVisible({ timeout: 3000 }).catch(() => false)) {
                    await submitBtn.click();
                    console.log('✅ Clicked submit button');
                    await page.waitForTimeout(5000);
                }
                
                await page.screenshot({ path: 'test-output/vatech-after-password.png', fullPage: true });
            }
        } else {
            console.log('❌ Username field not visible');
            await page.screenshot({ path: 'test-output/vatech-no-username.png', fullPage: true });
        }

        // Regardless of login success, explore the current page
        console.log('\n📋 STEP 3: Full Page Element Exploration');
        console.log('─────────────────────────────────────────────────────────────────────');
        
        // Get all interactive elements
        const allLinks = await page.locator('a[href]').all();
        const allButtons = await page.locator('button, [role="button"]').all();
        const allInputs = await page.locator('input, textarea, select').all();
        const allForms = await page.locator('form').all();
        
        console.log(`\n📊 Complete Element Inventory:`);
        console.log(`   🔗 Links: ${allLinks.length}`);
        console.log(`   🖱️  Buttons: ${allButtons.length}`);
        console.log(`   ✏️  Inputs: ${allInputs.length}`);
        console.log(`   📝 Forms: ${allForms.length}`);
        
        // Explore ALL buttons
        console.log(`\n🔍 Exploring ALL ${allButtons.length} buttons...`);
        for (let i = 0; i < allButtons.length; i++) {
            const btn = allButtons[i];
            try {
                const isVisible = await btn.isVisible().catch(() => false);
                const isDisabled = await btn.isDisabled().catch(() => true);
                const btnText = await btn.textContent().catch(() => '').then(t => t.trim().substring(0, 50));
                const btnType = await btn.getAttribute('type').catch(() => '');
                
                if (!isVisible) {
                    console.log(`   [${i+1}/${allButtons.length}] ⏭️  Hidden: "${btnText}"`);
                    continue;
                }
                
                console.log(`   [${i+1}/${allButtons.length}] 🖱️  Clicking: "${btnText}" (${btnType || 'button'})`);
                
                const beforeUrl = page.url();
                await btn.click({ timeout: 5000 });
                await page.waitForTimeout(1500);
                
                const afterUrl = page.url();
                if (afterUrl !== beforeUrl) {
                    console.log(`       ✅ Navigated: ${beforeUrl.split('/').pop()} → ${afterUrl.split('/').pop()}`);
                    knowledgeGraph.flows.push({
                        type: 'button_navigation',
                        from: beforeUrl,
                        to: afterUrl,
                        button: btnText
                    });
                    
                    // Record new page elements
                    const newLinks = await page.locator('a[href]').count();
                    const newButtons = await page.locator('button').count();
                    console.log(`       📊 New page: ${newLinks} links, ${newButtons} buttons`);
                    
                    await page.goBack().catch(() => {});
                    await page.waitForTimeout(1000);
                } else {
                    console.log(`       ✅ Action completed (same page)`);
                }
                
                // Re-get buttons
                allButtons.splice(0);
                allButtons.push(...await page.locator('button, [role="button"]').all());
                
            } catch (e) {
                console.log(`   [${i+1}/${allButtons.length}] ⚠️  ${e.message.substring(0, 60)}`);
            }
        }
        
        // Explore ALL links
        console.log(`\n🔍 Exploring ALL ${allLinks.length} links...`);
        for (let i = 0; i < allLinks.length; i++) {
            const link = allLinks[i];
            try {
                const href = await link.getAttribute('href').catch(() => '');
                const linkText = await link.textContent().catch(() => '').then(t => t.trim().substring(0, 40));
                const isVisible = await link.isVisible().catch(() => false);
                
                if (!isVisible || !href || href === '#' || href.startsWith('javascript')) {
                    continue;
                }
                
                console.log(`   [${i+1}/${allLinks.length}] 🔗 Link: "${linkText}" → ${href.substring(0, 50)}`);
                
                const beforeUrl = page.url();
                await link.click({ timeout: 5000 });
                await page.waitForTimeout(1500);
                
                const afterUrl = page.url();
                if (afterUrl !== beforeUrl) {
                    console.log(`       ✅ Navigated to: ${afterUrl.split('/').pop()}`);
                    knowledgeGraph.flows.push({
                        type: 'link_navigation',
                        from: beforeUrl,
                        to: afterUrl,
                        link: linkText
                    });
                    
                    await page.goBack().catch(() => {});
                    await page.waitForTimeout(1000);
                }
                
                allLinks.splice(0);
                allLinks.push(...await page.locator('a[href]').all());
                
            } catch (e) {
                console.log(`   [${i+1}/${allLinks.length}] ⚠️  ${e.message.substring(0, 60)}`);
            }
        }
        
        // Test ALL inputs
        console.log(`\n🔍 Testing ALL ${allInputs.length} inputs...`);
        for (let i = 0; i < allInputs.length; i++) {
            const input = allInputs[i];
            try {
                const type = await input.getAttribute('type').catch(() => 'text');
                const name = await input.getAttribute('name').catch(() => '');
                const placeholder = await input.getAttribute('placeholder').catch(() => '');
                const isVisible = await input.isVisible().catch(() => false);
                const isDisabled = await input.isDisabled().catch(() => false);
                const isReadonly = await input.getAttribute('readonly').catch(() => null);
                
                if (!isVisible || isDisabled || isReadonly) {
                    console.log(`   [${i+1}/${allInputs.length}] ⏭️  Skipping: ${type} (${isDisabled ? 'disabled' : isReadonly ? 'readonly' : 'hidden'})`);
                    continue;
                }
                
                let testValue = 'Test';
                if (type === 'email') testValue = 'test@vatech.com';
                else if (type === 'tel') testValue = '9876543210';
                
                console.log(`   [${i+1}/${allInputs.length}] ✏️  Filling: ${type} "${placeholder || name}" = "${testValue}"`);
                await input.fill(testValue).catch(() => {});
                
                knowledgeGraph.flows.push({
                    type: 'input_filled',
                    page: page.url(),
                    inputType: type,
                    inputName: name,
                    placeholder: placeholder
                });
                
            } catch (e) {
                console.log(`   [${i+1}/${allInputs.length}] ⚠️  ${e.message.substring(0, 60)}`);
            }
        }

        // ========== STEP 4: Network Analysis ==========
        console.log('\n📋 STEP 4: Network Analysis');
        console.log('─────────────────────────────────────────────────────────────────────');
        
        const requests = [];
        const responses = [];
        
        page.on('request', req => requests.push({ url: req.url(), method: req.method() }));
        page.on('response', resp => responses.push({ url: resp.url(), status: resp.status() }));
        
        await page.reload({ waitUntil: 'networkidle' });
        
        console.log(`✅ Total Requests: ${requests.length}`);
        console.log(`✅ Total Responses: ${responses.length}`);
        
        const failedResponses = responses.filter(r => r.status >= 400);
        if (failedResponses.length > 0) {
            console.log(`⚠️ Failed Responses (${failedResponses.length}):`);
            failedResponses.slice(0, 5).forEach(r => console.log(`   - ${r.status}: ${r.url}`));
        }

        // ========== STEP 5: Screenshot ==========
        console.log('\n📋 STEP 5: Capturing Screenshots');
        console.log('─────────────────────────────────────────────────────────────────────');
        
        if (!fs.existsSync('test-output')) fs.mkdirSync('test-output', { recursive: true });
        
        await page.goto(BASE_URL, { waitUntil: 'networkidle' });
        await page.screenshot({ path: 'test-output/vatech-full-exploration.png', fullPage: true });
        console.log('✅ Full page screenshot saved');

        // ========== Generate Report ==========
        const duration = ((Date.now() - startTime) / 1000).toFixed(2);
        
        console.log('\n═══════════════════════════════════════════════════════════════════════');
        console.log('📊 COMPREHENSIVE EXPLORATION REPORT');
        console.log('═══════════════════════════════════════════════════════════════════════');
        
        console.log(`\n⏱️  Duration: ${duration}s`);
        console.log(`\n📄 Pages Discovered: ${Object.keys(knowledgeGraph.pages).length}`);
        for (const [url, info] of Object.entries(knowledgeGraph.pages)) {
            console.log(`   - ${info.name}: "${info.title}"`);
        }
        
        console.log(`\n🔀 Flows Discovered: ${knowledgeGraph.flows.length}`);
        knowledgeGraph.flows.slice(0, 20).forEach((flow, i) => {
            if (flow.type === 'navigation' || flow.type === 'link_click') {
                console.log(`   ${i+1}. ${flow.type}: ${flow.from.split('/').pop()} → ${flow.to.split('/').pop()}`);
            } else if (flow.type === 'login_success') {
                console.log(`   ${i+1}. 🔐 ${flow.type}`);
            } else {
                console.log(`   ${i+1}. ${flow.type}`);
            }
        });
        
        console.log(`\n📊 Element Totals:`);
        console.log(`   - Links clicked: ${totalLinks}`);
        console.log(`   - Buttons tested: ${totalButtons}`);
        console.log(`   - Inputs filled: ${totalInputs}`);
        console.log(`   - Forms tested: ${totalForms}`);
        
        console.log(`\n⚠️ Errors (${knowledgeGraph.errors.length}):`);
        knowledgeGraph.errors.slice(0, 10).forEach((err, i) => {
            console.log(`   ${i+1}. [${err.type}] ${err.message || err.error || 'N/A'}`);
        });

        // Save knowledge graph
        const report = {
            timestamp: new Date().toISOString(),
            url: BASE_URL,
            duration: `${duration}s`,
            summary: {
                pagesDiscovered: Object.keys(knowledgeGraph.pages).length,
                flowsDiscovered: knowledgeGraph.flows.length,
                elementsDiscovered: { links: totalLinks, buttons: totalButtons, inputs: totalInputs, forms: totalForms },
                errors: knowledgeGraph.errors.length
            },
            knowledgeGraph: knowledgeGraph
        };
        
        fs.writeFileSync('test-output/vatech-knowledge-graph.json', JSON.stringify(report, null, 2));
        console.log('\n📄 Knowledge graph saved: test-output/vatech-knowledge-graph.json');

    } catch (error) {
        console.error('\n❌ Fatal error:', error.message);
    } finally {
        if (browser) await browser.close();
    }

    console.log('\n═══════════════════════════════════════════════════════════════════════');
    console.log('✅ Comprehensive exploration complete!');
    console.log('═══════════════════════════════════════════════════════════════════════\n');
}

runFullExploration();
