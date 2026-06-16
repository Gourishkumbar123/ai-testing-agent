const { chromium } = require('playwright');

async function main() {
    const browser = await chromium.launch({ headless: true });
    const page = await browser.newPage();
    
    console.log('1. Loading login page...');
    await page.goto('https://benefits.uat.vatechventures.com', { waitUntil: 'networkidle' });
    await page.screenshot({ path: 'test-output/debug-1-login.png', fullPage: true });
    
    // Enter phone
    console.log('2. Entering phone...');
    const inputs = await page.locator('input[type="text"]:not([readonly])').all();
    console.log(`   Found ${inputs.length} text inputs`);
    for (const input of inputs) {
        const placeholder = await input.getAttribute('placeholder').catch(() => '');
        const readonly = await input.getAttribute('readonly').catch(() => null);
        console.log(`   Input: placeholder="${placeholder}", readonly=${readonly}`);
    }
    
    // Fill the phone field (should be the one with placeholder containing numbers)
    const phoneInput = page.locator('input[placeholder*="99"], input[placeholder*="phone" i]').first();
    if (await phoneInput.isVisible().catch(() => false)) {
        await phoneInput.fill('8147429806');
    } else {
        // Try the last editable input
        const lastInput = inputs[inputs.length - 1];
        await lastInput.fill('8147429806');
    }
    
    // Click Next
    console.log('3. Clicking Next...');
    await page.locator('button[type="submit"]').first().click();
    await page.waitForTimeout(3000);
    await page.screenshot({ path: 'test-output/debug-2-after-next.png', fullPage: true });
    
    // Enter password
    console.log('4. Entering password...');
    const pwdInput = page.locator('input[type="password"]').first();
    if (await pwdInput.isVisible().catch(() => false)) {
        await pwdInput.fill('Vatech@123');
    }
    await page.screenshot({ path: 'test-output/debug-3-password.png', fullPage: true });
    
    // Submit login
    console.log('5. Submitting login...');
    await page.locator('button[type="submit"]').first().click();
    await page.waitForTimeout(5000);
    await page.screenshot({ path: 'test-output/debug-4-after-login.png', fullPage: true });
    
    const url = page.url();
    console.log(`   URL: ${url}`);
    
    // Handle profile selection
    if (url.includes('multiprofilepage')) {
        console.log('\n6. Profile Selection Page');
        console.log('   URL contains: multiprofilepage');
        
        // Wait a bit more
        await page.waitForTimeout(2000);
        await page.screenshot({ path: 'test-output/debug-5-profiles.png', fullPage: true });
        
        // List ALL elements on the page
        console.log('\n   ALL clickable elements:');
        
        // Buttons
        const buttons = await page.locator('button').all();
        console.log(`   Buttons (${buttons.length}):`);
        for (let i = 0; i < buttons.length; i++) {
            const text = await buttons[i].textContent().catch(() => '').then(t => t.trim());
            const visible = await buttons[i].isVisible().catch(() => false);
            const disabled = await buttons[i].isDisabled().catch(() => true);
            console.log(`      [${i}] "${text}" visible=${visible} disabled=${disabled}`);
        }
        
        // Cards
        const cards = await page.locator('.card, .profile-card, [role="button"], .hw-card').all();
        console.log(`   Cards (${cards.length}):`);
        for (let i = 0; i < cards.length; i++) {
            const text = await cards[i].textContent().catch(() => '').then(t => t.trim().substring(0, 50));
            const visible = await cards[i].isVisible().catch(() => false);
            console.log(`      [${i}] "${text}" visible=${visible}`);
        }
        
        // Divs that might be clickable
        const divs = await page.locator('div[class*="card"], div[class*="profile"], div[class*="select"]').all();
        console.log(`   Potential profile divs (${divs.length}):`);
        for (let i = 0; i < Math.min(divs.length, 10); i++) {
            const cls = await divs[i].getAttribute('class').catch(() => '');
            const text = await divs[i].textContent().catch(() => '').then(t => t.trim().substring(0, 30));
            const visible = await divs[i].isVisible().catch(() => false);
            console.log(`      [${i}] class="${cls}" text="${text}" visible=${visible}`);
        }
        
        // Try to find any clickable element with profile text
        console.log('\n   Looking for profile elements...');
        
        // Try clicking first non-Back button
        for (const btn of buttons) {
            const text = await btn.textContent().catch(() => '').then(t => t.trim());
            const visible = await btn.isVisible().catch(() => false);
            if (visible && text && text !== 'Back' && text.length > 2) {
                console.log(`   Clicking button: "${text}"`);
                await btn.click({ timeout: 5000 });
                await page.waitForTimeout(3000);
                await page.screenshot({ path: 'test-output/debug-6-after-profile.png', fullPage: true });
                console.log(`   New URL: ${page.url()}`);
                break;
            }
        }
        
        // If still on multiprofilepage, try clicking the empty cards
        if (page.url().includes('multiprofilepage')) {
            console.log('\n   Trying to click profile cards...');
            
            // Try clicking the first visible card
            for (let i = 0; i < cards.length; i++) {
                const visible = await cards[i].isVisible().catch(() => false);
                const cls = await cards[i].getAttribute('class').catch(() => '');
                const boundingBox = await cards[i].boundingBox().catch(() => null);
                
                console.log(`   Card [${i}]: visible=${visible}, class="${cls}", bbox=${JSON.stringify(boundingBox)}`);
                
                if (visible && boundingBox) {
                    console.log(`   Clicking card [${i}] at (${boundingBox.x + boundingBox.width/2}, ${boundingBox.y + boundingBox.height/2})`);
                    await page.mouse.click(boundingBox.x + boundingBox.width/2, boundingBox.y + boundingBox.height/2);
                    await page.waitForTimeout(3000);
                    await page.screenshot({ path: `test-output/debug-6-after-card-${i}.png`, fullPage: true });
                    console.log(`   New URL: ${page.url()}`);
                    
                    if (!page.url().includes('multiprofilepage')) {
                        console.log(`   ✅ Navigated away from multiprofilepage!`);
                        break;
                    }
                }
            }
        }
    }
    
    // If we're not on login anymore, explore
    if (!page.url().includes('login')) {
        console.log('\n7. Dashboard Exploration');
        console.log(`   Title: ${await page.title()}`);
        console.log(`   URL: ${page.url()}`);
        
        await page.screenshot({ path: 'test-output/debug-7-dashboard.png', fullPage: true });
        
        // Get all navigation links
        const links = await page.locator('a[href]').all();
        console.log(`\n   Links (${links.length}):`);
        for (const link of links) {
            const href = await link.getAttribute('href').catch(() => '');
            const text = await link.textContent().catch(() => '').then(t => t.trim());
            console.log(`      "${text}" → ${href}`);
        }
        
        // Get all buttons
        const buttons = await page.locator('button').all();
        console.log(`\n   Buttons (${buttons.length}):`);
        for (const btn of buttons) {
            const text = await btn.textContent().catch(() => '').then(t => t.trim());
            const visible = await btn.isVisible().catch(() => false);
            if (visible && text) {
                console.log(`      "${text}"`);
            }
        }
        
        // Click each navigation link
        console.log('\n8. Testing Navigation Links');
        for (const link of links) {
            const href = await link.getAttribute('href').catch(() => '');
            const text = await link.textContent().catch(() => '').then(t => t.trim());
            
            if (!href || href === '#' || href.includes('tel:') || href.includes('mailto:')) continue;
            
            console.log(`   Testing: "${text}"`);
            try {
                const before = page.url();
                await link.click({ timeout: 3000 });
                await page.waitForTimeout(2000);
                const after = page.url();
                
                if (after !== before) {
                    console.log(`      ✅ → ${after.split('/').pop()}`);
                    await page.screenshot({ path: `test-output/debug-${text.toLowerCase()}.png`, fullPage: true });
                    await page.goBack().catch(() => {});
                    await page.waitForTimeout(500);
                } else {
                    console.log(`      ⚠️  Same page`);
                }
            } catch (e) {
                console.log(`      ❌ ${e.message.substring(0, 50)}`);
            }
        }
    }
    
    console.log('\nDone!');
    await browser.close();
}

main().catch(console.error);