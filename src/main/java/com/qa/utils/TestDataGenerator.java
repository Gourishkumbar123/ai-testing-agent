package com.qa.utils;

import java.util.*;

/**
 * 🎲 Test Data Generator - Provides test data for data-driven testing.
 */
public class TestDataGenerator {

    private static final String[] FIRST_NAMES = {"John", "Jane", "Bob", "Alice", "Charlie", "Diana"};
    private static final String[] LAST_NAMES = {"Smith", "Doe", "Johnson", "Williams", "Brown", "Jones"};
    private static final String[] DOMAINS = {"example.com", "test.com", "demo.com", "mail.com"};
    private static final String[] STREETS = {"Main St", "Oak Ave", "Park Blvd", "First St", "Second Ave"};

    /**
     * Generate random email
     */
    public static String generateEmail() {
        return generateRandomString(8) + "@" + randomItem(DOMAINS);
    }

    /**
     * Generate random username
     */
    public static String generateUsername() {
        return generateRandomString(6) + randomInt(100, 999);
    }

    /**
     * Generate random password
     */
    public static String generatePassword() {
        return "Pass@" + generateRandomString(8) + randomInt(10, 99);
    }

    /**
     * Generate full name
     */
    public static String generateFullName() {
        return randomItem(FIRST_NAMES) + " " + randomItem(LAST_NAMES);
    }

    /**
     * Generate phone number
     */
    public static String generatePhoneNumber() {
        return String.format("+1-%03d-%03d-%04d", 
            randomInt(200, 999), randomInt(100, 999), randomInt(1000, 9999));
    }

    /**
     * Generate random string
     */
    public static String generateRandomString(int length) {
        String chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz";
        StringBuilder sb = new StringBuilder();
        Random random = new Random();
        for (int i = 0; i < length; i++) {
            sb.append(chars.charAt(random.nextInt(chars.length())));
        }
        return sb.toString();
    }

    /**
     * Generate random integer
     */
    public static int randomInt(int min, int max) {
        return new Random().nextInt(max - min + 1) + min;
    }

    /**
     * Get random item from array
     */
    public static <T> T randomItem(T[] array) {
        return array[new Random().nextInt(array.length)];
    }

    /**
     * Generate SQL injection payloads
     */
    public static String[] getSQLInjectionPayloads() {
        return new String[]{
            "' OR '1'='1",
            "'; DROP TABLE users;--",
            "' OR 1=1--",
            "admin'--",
            "' UNION SELECT * FROM users--",
            "1' AND '1'='1",
            "' OR 'a'='a",
            "1; SELECT * FROM users"
        };
    }

    /**
     * Generate XSS payloads
     */
    public static String[] getXSSPayloads() {
        return new String[]{
            "<script>alert('XSS')</script>",
            "<img src=x onerror=alert('XSS')>",
            "<svg onload=alert('XSS')>",
            "javascript:alert('XSS')",
            "<body onload=alert('XSS')>",
            "<iframe src=javascript:alert('XSS')>",
            "'-alert('XSS')-'",
            "\"><script>alert('XSS')</script>"
        };
    }

    /**
     * Generate boundary values
     */
    public static Object[] getBoundaryValues() {
        return new Object[]{null, "", "a", "A", generateRandomString(255), generateRandomString(1000)};
    }

    /**
     * Generate invalid email formats
     */
    public static String[] getInvalidEmails() {
        return new String[]{
            "notanemail",
            "@nodomain.com",
            "spaces in@email.com",
            "no@domain",
            "",
            generateRandomString(50) + "@" + generateRandomString(100) + ".com"
        };
    }

    /**
     * Generate valid test users
     */
    public static Map<String, String>[] getTestUsers() {
        Map<String, String>[] users = new HashMap[3];
        
        users[0] = new HashMap<>();
        users[0].put("username", "admin");
        users[0].put("password", "admin123");
        users[0].put("role", "admin");

        users[1] = new HashMap<>();
        users[1].put("username", "user");
        users[1].put("password", "user123");
        users[1].put("role", "user");

        users[2] = new HashMap<>();
        users[2].put("username", "guest");
        users[2].put("password", "guest123");
        users[2].put("role", "guest");

        return users;
    }

    /**
     * Generate UUID
     */
    public static String generateUUID() {
        return UUID.randomUUID().toString();
    }

    /**
     * Generate date in format
     */
    public static String generateDate(String format) {
        // Simple implementation
        return "2024-01-15";
    }
}
