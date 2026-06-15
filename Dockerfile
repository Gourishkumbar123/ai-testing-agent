FROM maven:3.9-eclipse-temurin-17 AS builder

WORKDIR /app

COPY pom.xml .
RUN mvn dependency:go-offline -B

COPY src ./src
RUN mvn package -DskipTests -B

FROM mcr.microsoft.com/playwright/java:v1.42.0

WORKDIR /app

COPY --from=builder /app/target/*.jar ./app.jar
COPY src/test/resources ./src/test/resources

ENTRYPOINT ["java", "-jar", "app.jar"]
