FROM maven:3.9-eclipse-temurin-17 AS builder

WORKDIR /app

# Copy dependency files first for caching
COPY pom.xml .
RUN mvn dependency:go-offline -B || echo "Dependencies may need network"

# Copy source and build
COPY src ./src
RUN mvn package -DskipTests -B || echo "Build may need further configuration"

# Production stage
FROM eclipse-temurin:17-jre-alpine

WORKDIR /app

# Create non-root user for security
RUN addgroup -g 1001 -S appgroup && \
    adduser -u 1001 -S appuser -G appgroup

# Copy jar from builder
COPY --from=builder /app/target/*.jar /app/app.jar
COPY --from=builder /app/src/test/resources /app/resources

# Create output directories
RUN mkdir -p /app/test-output/screenshots /app/test-output/videos /app/test-output/traces && \
    chown -R appuser:appgroup /app

USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD wget --no-verbose --tries=1 --spider http://localhost:8080/health || exit 1

# Expose port
EXPOSE 8080

# JVM optimizations for container
ENV JAVA_OPTS="-XX:+UseContainerSupport -XX:MaxRAMPercentage=75.0 -XX:+UseG1GC -XX:+ExitOnOutOfMemoryError"

# Default command
ENTRYPOINT ["sh", "-c", "java $JAVA_OPTS -jar /app/app.jar"]
