package com.qa.utils;

import com.microsoft.playwright.*;

/**
 * Main runner to download browsers and execute tests.
 */
public class PlaywrightRunner {
    public static void main(String[] args) {
        System.out.println("===========================================");
        System.out.println("🤖 AI-Powered Playwright Testing Framework");
        System.out.println("===========================================");
        
        if (args.length > 0 && args[0].equals("install")) {
            System.out.println("\n📦 Installing Playwright browsers...");
            PlaywrightSetup.installBrowsers();
            System.out.println("✅ Browsers installed successfully!");
        } else {
            System.out.println("\n🚀 Use 'mvn test' to run tests");
            System.out.println("📖 Or use 'mvn exec:java -Dexec.mainClass=com.qa.utils.PlaywrightRunner -Dexec.args=install' to install browsers");
        }
    }
}
