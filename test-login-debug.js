const { chromium } = require('playwright');

async function main() {
    const browser = await chromium.launch({ headless: true });
    const page = await browser.newPage();
    
    console.log('Loading page...');
    await page.goto('https://benefits.uat.vatechventures.com', { waitUntil: 'networkidle' });
    await page.screenshot({ path: 'test-output/debug-01-login.png', fullPage: true });
    
    // Find and fill username
    console.log('Looking for username input...');
    const inputs = await page.locator('input').all();
    console.log(`Found ${inputs.length} inputs`);
    
    for (let i = 0; i < inputs.length; i++) {
        const type = await inputs[i].getAttribute('type');
        const readonly = await inputs[i].getAttribute('readonly');
        const placeholder = await inputs[i].getAttribute('placeholder');
        console.log(`Input ${i}: type=${type}, readonly=${readonly}, placeholder=${placeholder}`);
    }
    
    // Fill first editable text input
    const usernameField = page.locator('input[type="text"]:not([readonly]), input:not([readonly]):not([type])').first();
    if (await usernameField.isVisible()) {
        await usernameField.fill('8147429806');
        console.log('Filled username');
    }
    
    // Click Next
    await page.locator('button[type="submit"]').first().click();
    console.log('Clicked Next');
    await page.waitForTimeout(3000);
    await page.screenshot({ path: 'test-output/debug-02-after-next.png', fullPage: true });
    
    // Check for password input
    console.log('Looking for password input...');
    const pwdInputs = await page.locator('input[type="password"]').all();
    console.log(`Found ${pwdInputs.length} password inputs`);
    
    if (pwdInputs.length > 0 && await pwdInputs[0].isVisible()) {
        await pwdInputs[0].fill('Vatech@123');
        console.log('Filled password');
        await page.screenshot({ path: 'test-output/debug-03-password-filled.png', fullPage: true });
        
        // Click submit
        await page.locator('button[type="submit"]').first().click();
        console.log('Clicked Login');
        await page.waitForTimeout(5000);
        await page.screenshot({ path: 'test-output/debug-04-after-login.png', fullPage: true });
        
        console.log(`Final URL: ${page.url()}`);
        
        // If login successful, explore
        if (!page.url().includes('login')) {
            console.log('LOGIN SUCCESS!');
            
            // Get all buttons on dashboard
            const dashButtons = await page.locator('button').all();
            console.log(`Dashboard has ${dashButtons.length} buttons`);
            
            for (const btn of dashButtons) {
                const text = await btn.textContent().catch(() => '');
                const visible = await btn.isVisible().catch(() => false);
                if (visible && text.trim()) {
                    console.log(`  Button: "${text.trim()}"`);
                }
            }
            
            // Get all links
            const links = await page.locator('a[href]').all();
            console.log(`Dashboard has ${links.length} links`);
        }
    } else {
        console.log('Password input not found!');
        console.log('Page title:', await page.title());
        console.log('Current URL:', page.url());
    }
    
    await browser.close();
}

main().catch(console.error);