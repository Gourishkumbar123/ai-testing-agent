package com.qa.utils;

import java.util.concurrent.*;

/**
 * 🔄 Flaky Test Handler - Automatic retry with smart backoff.
 */
public class FlakyTestHandler {
    private static final int DEFAULT_MAX_RETRIES = 3;
    private static final long INITIAL_BACKOFF_MS = 1000;
    private static final double BACKOFF_MULTIPLIER = 2.0;

    /**
     * Execute with retry and exponential backoff
     */
    public static <T> T executeWithRetry(Callable<T> operation, int maxRetries) throws Exception {
        Exception lastException = null;
        long backoff = INITIAL_BACKOFF_MS;

        for (int i = 0; i <= maxRetries; i++) {
            try {
                return operation.call();
            } catch (Exception e) {
                lastException = e;
                if (i < maxRetries) {
                    System.out.println("[FlakyHandler] Retry " + (i + 1) + " after " + backoff + "ms");
                    Thread.sleep(backoff);
                    backoff = (long) (backoff * BACKOFF_MULTIPLIER);
                }
            }
        }

        throw lastException;
    }

    /**
     * Execute with default retries
     */
    public static <T> T executeWithRetry(Callable<T> operation) throws Exception {
        return executeWithRetry(operation, DEFAULT_MAX_RETRIES);
    }

    /**
     * Check if exception is retriable
     */
    public static boolean isRetriable(Exception e) {
        String message = e.getMessage().toLowerCase();
        return message.contains("timeout") ||
               message.contains("connection") ||
               message.contains("network") ||
               message.contains("stale element") ||
               message.contains("element not found");
    }
}
