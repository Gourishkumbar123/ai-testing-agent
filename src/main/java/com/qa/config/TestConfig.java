package com.qa.config;

import java.io.FileInputStream;
import java.io.IOException;
import java.util.Properties;

/**
 * Central configuration management for the AI Testing Framework.
 * Loads configuration from config.properties and environment variables.
 */
public class TestConfig {
    private static TestConfig instance;
    private Properties properties;

    // Configuration keys
    public static final String BASE_URL = "base.url";
    public static final String BROWSER = "browser";
    public static final String HEADLESS = "headless";
    public static final String TIMEOUT = "timeout";
    public static final String PARALLEL_THREADS = "parallel.threads";
    public static final String SCREENSHOT_ON_FAILURE = "screenshot.on.failure";
    public static final String VIDEO_RECORDING = "video.recording";
    public static final String TRACE_VIEWER = "trace.viewer";
    public static final String MEMORY_FILE_PATH = "memory.file.path";
    public static final String KNOWLEDGE_GRAPH_PATH = "knowledge.graph.path";
    public static final String BUG_INTELLIGENCE_PATH = "bug.intelligence.path";

    private TestConfig() {
        properties = new Properties();
        loadConfiguration();
    }

    public static synchronized TestConfig getInstance() {
        if (instance == null) {
            instance = new TestConfig();
        }
        return instance;
    }

    private void loadConfiguration() {
        String configPath = System.getProperty("config.path", 
            "src/test/resources/config.properties");
        
        try (FileInputStream fis = new FileInputStream(configPath)) {
            properties.load(fis);
        } catch (IOException e) {
            // Use defaults if config file not found
            setDefaults();
        }

        // Override with environment variables
        overrideFromEnv();
    }

    private void setDefaults() {
        properties.setProperty(BASE_URL, "https://example.com");
        properties.setProperty(BROWSER, "chromium");
        properties.setProperty(HEADLESS, "true");
        properties.setProperty(TIMEOUT, "30000");
        properties.setProperty(PARALLEL_THREADS, "3");
        properties.setProperty(SCREENSHOT_ON_FAILURE, "true");
        properties.setProperty(VIDEO_RECORDING, "false");
        properties.setProperty(TRACE_VIEWER, "false");
        properties.setProperty(MEMORY_FILE_PATH, "src/test/resources/memory/testedModules.json");
        properties.setProperty(KNOWLEDGE_GRAPH_PATH, "src/test/resources/memory/knowledgeGraph.json");
        properties.setProperty(BUG_INTELLIGENCE_PATH, "src/test/resources/memory/bugIntelligence.json");
    }

    private void overrideFromEnv() {
        if (System.getenv("BASE_URL") != null) {
            properties.setProperty(BASE_URL, System.getenv("BASE_URL"));
        }
        if (System.getenv("BROWSER") != null) {
            properties.setProperty(BROWSER, System.getenv("BROWSER"));
        }
        if (System.getenv("HEADLESS") != null) {
            properties.setProperty(HEADLESS, System.getenv("HEADLESS"));
        }
    }

    public String getProperty(String key) {
        return properties.getProperty(key);
    }

    public String getProperty(String key, String defaultValue) {
        return properties.getProperty(key, defaultValue);
    }

    public int getIntProperty(String key, int defaultValue) {
        String value = properties.getProperty(key);
        return value != null ? Integer.parseInt(value) : defaultValue;
    }

    public boolean getBooleanProperty(String key, boolean defaultValue) {
        String value = properties.getProperty(key);
        return value != null ? Boolean.parseBoolean(value) : defaultValue;
    }

    // Getters for common configurations
    public String getBaseUrl() {
        return getProperty(BASE_URL);
    }

    public String getBrowser() {
        return getProperty(BROWSER, "chromium");
    }

    public boolean isHeadless() {
        return getBooleanProperty(HEADLESS, true);
    }

    public int getTimeout() {
        return getIntProperty(TIMEOUT, 30000);
    }

    public int getParallelThreads() {
        return getIntProperty(PARALLEL_THREADS, 3);
    }

    public boolean isScreenshotOnFailure() {
        return getBooleanProperty(SCREENSHOT_ON_FAILURE, true);
    }

    public boolean isVideoRecording() {
        return getBooleanProperty(VIDEO_RECORDING, false);
    }

    public boolean isTraceViewer() {
        return getBooleanProperty(TRACE_VIEWER, false);
    }

    public String getMemoryFilePath() {
        return getProperty(MEMORY_FILE_PATH, "src/test/resources/memory/testedModules.json");
    }

    public String getKnowledgeGraphPath() {
        return getProperty(KNOWLEDGE_GRAPH_PATH);
    }

    public String getBugIntelligencePath() {
        return getProperty(BUG_INTELLIGENCE_PATH);
    }
}
