package com.qa.utils;

import com.fasterxml.jackson.databind.*;
import com.qa.config.TestConfig;
import com.qa.pages.DashboardPage;

import java.io.*;
import java.nio.file.*;
import java.time.*;
import java.util.*;

/**
 * 🧠 Intelligent Application Memory System
 * Maintains persistent knowledge of tested modules, workflows, and coverage gaps.
 */
public class MemoryTracker {
    private static MemoryTracker instance;
    private TestConfig config;
    private ObjectMapper mapper;
    private MemoryData memory;

    // Memory file paths
    private String memoryFilePath;
    private String knowledgeGraphPath;
    private String bugIntelligencePath;

    private MemoryTracker() {
        this.config = TestConfig.getInstance();
        this.mapper = new ObjectMapper();
        this.mapper.enable(SerializationFeature.INDENT_OUTPUT);
        
        this.memoryFilePath = config.getMemoryFilePath();
        this.knowledgeGraphPath = config.getKnowledgeGraphPath();
        this.bugIntelligencePath = config.getBugIntelligencePath();
        
        loadMemory();
    }

    public static synchronized MemoryTracker getInstance() {
        if (instance == null) {
            instance = new MemoryTracker();
        }
        return instance;
    }

    // ============ MEMORY MANAGEMENT ============

    /**
     * Load memory from file
     */
    private void loadMemory() {
        try {
            File memoryFile = new File(memoryFilePath);
            if (memoryFile.exists()) {
                memory = mapper.readValue(memoryFile, MemoryData.class);
                System.out.println("[MemoryTracker] Loaded memory with " + 
                    memory.modules.size() + " modules");
            } else {
                memory = new MemoryData();
                saveMemory();
            }
        } catch (Exception e) {
            System.out.println("[MemoryTracker] Error loading memory: " + e.getMessage());
            memory = new MemoryData();
        }
    }

    /**
     * Save memory to file
     */
    public synchronized void saveMemory() {
        try {
            Path path = Paths.get(memoryFilePath);
            path.getParent().toFile().mkdirs();
            mapper.writeValue(path.toFile(), memory);
            System.out.println("[MemoryTracker] Memory saved");
        } catch (Exception e) {
            System.out.println("[MemoryTracker] Error saving memory: " + e.getMessage());
        }
    }

    /**
     * Record a tested module
     */
    public void recordModuleTest(String moduleName, int testCaseCount, List<String> coverageTypes) {
        ModuleMemory module = memory.modules.getOrDefault(moduleName, new ModuleMemory());
        module.tested = true;
        module.testCases = module.testCases + testCaseCount;
        module.lastTested = LocalDateTime.now().toString();
        module.coverage = new HashSet<>(coverageTypes);
        memory.modules.put(moduleName, module);
        saveMemory();
    }

    /**
     * Mark a module as discovered
     */
    public void recordModuleDiscovery(String moduleName, String description) {
        ModuleMemory module = memory.modules.getOrDefault(moduleName, new ModuleMemory());
        module.discovered = true;
        module.description = description;
        module.firstDiscovered = module.firstDiscovered != null ? 
            module.firstDiscovered : LocalDateTime.now().toString();
        memory.modules.put(moduleName, module);
        saveMemory();
    }

    /**
     * Record a page visit
     */
    public void recordPageVisit(String pageName, String url) {
        PageMemory page = memory.pages.getOrDefault(pageName, new PageMemory());
        page.url = url;
        page.visited = true;
        page.lastVisited = LocalDateTime.now().toString();
        page.visitCount++;
        memory.pages.put(pageName, page);
        saveMemory();
    }

    /**
     * Record a workflow execution
     */
    public void recordWorkflow(String workflowName, List<String> steps, boolean success) {
        WorkflowMemory workflow = memory.workflows.getOrDefault(workflowName, new WorkflowMemory());
        workflow.steps = steps;
        workflow.lastExecuted = LocalDateTime.now().toString();
        workflow.successCount = success ? workflow.successCount + 1 : workflow.successCount;
        workflow.failureCount = success ? workflow.failureCount : workflow.failureCount + 1;
        memory.workflows.put(workflowName, workflow);
        saveMemory();
    }

    /**
     * Check if module has been tested
     */
    public boolean isModuleTested(String moduleName) {
        ModuleMemory module = memory.modules.get(moduleName);
        return module != null && module.tested;
    }

    /**
     * Check if module has been discovered
     */
    public boolean isModuleDiscovered(String moduleName) {
        ModuleMemory module = memory.modules.get(moduleName);
        return module != null && module.discovered;
    }

    /**
     * Check if page has been visited
     */
    public boolean isPageVisited(String pageName) {
        PageMemory page = memory.pages.get(pageName);
        return page != null && page.visited;
    }

    /**
     * Get all untested modules
     */
    public List<String> getUntestedModules() {
        List<String> untested = new ArrayList<>();
        for (Map.Entry<String, ModuleMemory> entry : memory.modules.entrySet()) {
            if (entry.getValue().discovered && !entry.getValue().tested) {
                untested.add(entry.getKey());
            }
        }
        return untested;
    }

    /**
     * Get all undiscovered modules (from knowledge graph)
     */
    public List<String> getUndiscoveredModules() {
        List<String> undiscovered = new ArrayList<>();
        for (Map.Entry<String, ModuleMemory> entry : memory.modules.entrySet()) {
            if (!entry.getValue().discovered) {
                undiscovered.add(entry.getKey());
            }
        }
        return undiscovered;
    }

    /**
     * Get coverage insights
     */
    public CoverageInsights getCoverageInsights() {
        CoverageInsights insights = new CoverageInsights();
        
        int totalModules = memory.modules.size();
        int testedModules = 0;
        int partiallyTested = 0;
        
        for (ModuleMemory module : memory.modules.values()) {
            if (module.tested) {
                testedModules++;
                if (module.coverage.size() < 4) {
                    partiallyTested++;
                }
            }
        }
        
        insights.totalModules = totalModules;
        insights.testedModules = testedModules;
        insights.untestedModules = totalModules - testedModules;
        insights.partiallyTestedModules = partiallyTested;
        insights.coveragePercentage = totalModules > 0 ? 
            (testedModules * 100.0 / totalModules) : 0;
        
        return insights;
    }

    /**
     * Generate improvement suggestions
     */
    public List<String> generateSuggestions() {
        List<String> suggestions = new ArrayList<>();
        CoverageInsights insights = getCoverageInsights();
        
        if (insights.untestedModules > 0) {
            suggestions.add(String.format("⚠️ %d modules discovered but never tested", 
                insights.untestedModules));
        }
        
        for (String untested : getUntestedModules()) {
            suggestions.add("🔴 " + untested + " needs testing");
        }
        
        for (WorkflowMemory workflow : memory.workflows.values()) {
            if (workflow.failureCount > 0) {
                suggestions.add(String.format("🐛 %s has %d failures - needs attention", 
                    workflow.steps, workflow.failureCount));
            }
        }
        
        if (suggestions.isEmpty()) {
            suggestions.add("✅ All modules are well tested!");
        }
        
        return suggestions;
    }

    // ============ KNOWLEDGE GRAPH ============

    /**
     * Add node to knowledge graph
     */
    public void addToKnowledgeGraph(String parentPage, String childPage, String relation) {
        GraphNode parent = memory.knowledgeGraph.computeIfAbsent(parentPage, k -> new GraphNode());
        parent.name = parentPage;
        parent.children.add(new GraphEdge(childPage, relation));
        
        GraphNode child = memory.knowledgeGraph.computeIfAbsent(childPage, k -> new GraphNode());
        child.name = childPage;
        child.parents.add(parentPage);
        
        saveMemory();
    }

    /**
     * Build knowledge graph from page analysis
     */
    public void buildFromPageAnalysis(String currentPage, DashboardPage.PageAnalysis analysis) {
        recordPageVisit(currentPage, analysis.url);
        
        // Add menu items as child pages
        if (analysis.menuItems != null) {
            for (String menuItem : analysis.menuItems) {
                addToKnowledgeGraph(currentPage, menuItem, "navigation");
            }
        }
        
        // Record all discovered elements
        if (analysis.buttons != null) {
            for (DashboardPage.ElementInfo btn : analysis.buttons) {
                // Track buttons as element inventory
            }
        }
        
        saveMemory();
    }

    /**
     * Get navigation path to a module
     */
    public List<String> getNavigationPath(String targetModule) {
        List<String> path = new ArrayList<>();
        GraphNode node = memory.knowledgeGraph.get(targetModule);
        if (node != null && node.parents != null && !node.parents.isEmpty()) {
            path.addAll(node.parents);
        }
        path.add(targetModule);
        return path;
    }

    /**
     * Get knowledge graph as tree
     */
    public String getKnowledgeTree() {
        StringBuilder tree = new StringBuilder();
        tree.append("📊 Application Knowledge Graph\n\n");
        
        for (Map.Entry<String, GraphNode> entry : memory.knowledgeGraph.entrySet()) {
            String parent = entry.getKey();
            List<GraphEdge> children = entry.getValue().children;
            
            tree.append(parent).append("\n");
            for (GraphEdge child : children) {
                tree.append("├── ").append(child.target).append(" (").append(child.relation).append(")\n");
            }
        }
        
        return tree.toString();
    }

    // ============ DATA CLASSES ============

    public static class MemoryData {
        public Map<String, ModuleMemory> modules = new HashMap<>();
        public Map<String, PageMemory> pages = new HashMap<>();
        public Map<String, WorkflowMemory> workflows = new HashMap<>();
        public Map<String, GraphNode> knowledgeGraph = new HashMap<>();
        public String lastUpdated;
        
        public MemoryData() {
            this.lastUpdated = LocalDateTime.now().toString();
        }
    }

    public static class ModuleMemory {
        public boolean tested;
        public boolean discovered;
        public int testCases;
        public String lastTested;
        public String firstDiscovered;
        public String description;
        public Set<String> coverage = new HashSet<>();
    }

    public static class PageMemory {
        public String url;
        public boolean visited;
        public String lastVisited;
        public int visitCount;
    }

    public static class WorkflowMemory {
        public List<String> steps;
        public String lastExecuted;
        public int successCount;
        public int failureCount;
    }

    public static class GraphNode {
        public String name;
        public Set<String> parents = new HashSet<>();
        public List<GraphEdge> children = new ArrayList<>();
    }

    public static class GraphEdge {
        public String target;
        public String relation;
        
        public GraphEdge(String target, String relation) {
            this.target = target;
            this.relation = relation;
        }
    }

    public static class CoverageInsights {
        public int totalModules;
        public int testedModules;
        public int untestedModules;
        public int partiallyTestedModules;
        public double coveragePercentage;
    }
}
