.PHONY: help build test test-all clean docker-build docker-push docker-run \
        k8s-deploy k8s-delete helm-install helm-upgrade helm-uninstall \
        install format

# Variables
IMAGE_NAME := playwright-tests
IMAGE_REGISTRY := ghcr.io
IMAGE_TAG := latest
HELM_CHART := ./helm/playwright-tests
KUBECONFIG_FILE := kubeconfig

# Default target
help:
	@echo "AI-Powered Playwright E2E Testing Framework"
	@echo ""
	@echo "Available targets:"
	@echo "  build          - Build the project with Maven"
	@echo "  test           - Run tests with Maven"
	@echo "  test-all       - Run all browser tests"
	@echo "  clean          - Clean build artifacts"
	@echo "  docker-build   - Build Docker image"
	@echo "  docker-push    - Push Docker image to registry"
	@echo "  docker-run     - Run tests in Docker"
	@echo "  k8s-deploy     - Deploy to Kubernetes"
	@echo "  k8s-delete     - Delete Kubernetes deployment"
	@echo "  helm-install   - Install Helm chart"
	@echo "  helm-upgrade   - Upgrade Helm chart"
	@echo "  helm-uninstall - Uninstall Helm chart"
	@echo "  install        - Install dependencies and browsers"
	@echo "  format         - Format code"

# Build the project
build:
	mvn clean package -DskipTests

# Run tests
test:
	mvn test

# Run specific test class
test-class:
	mvn test -Dtest=$(TEST_CLASS)

# Run all browser tests
test-all:
	@echo "Running Chromium tests..."
	mvn test -Dplaywright.browser=chromium
	@echo "Running Firefox tests..."
	mvn test -Dplaywright.browser=firefox
	@echo "Running WebKit tests..."
	mvn test -Dplaywright.browser=webkit

# Clean build artifacts
clean:
	mvn clean
	rm -rf test-output/
	rm -rf playwright-report/

# Install dependencies and browsers
install:
	mvn clean install -DskipTests
	mvn exec:java -Dexec.mainClass="com.qa.utils.PlaywrightRunner" -Dexec.args="install"

# Format code
format:
	mvn formatter:format

# Docker targets
docker-build:
	docker build -t $(IMAGE_NAME):$(IMAGE_TAG) .

docker-build-no-cache:
	docker build --no-cache -t $(IMAGE_NAME):$(IMAGE_TAG) .

docker-tag-latest:
	docker tag $(IMAGE_NAME):$(IMAGE_TAG) $(IMAGE_REGISTRY)/$(IMAGE_NAME):latest

docker-tag-version:
	docker tag $(IMAGE_NAME):$(IMAGE_TAG) $(IMAGE_REGISTRY)/$(IMAGE_NAME):$(IMAGE_TAG)

docker-push:
	docker push $(IMAGE_REGISTRY)/$(IMAGE_NAME):latest
	docker push $(IMAGE_REGISTRY)/$(IMAGE_NAME):$(IMAGE_TAG)

docker-run:
	docker run --rm \
		-e BASE_URL=$(BASE_URL) \
		-e BROWSER=$(BROWSER) \
		-v $(PWD)/test-output:/app/test-output \
		$(IMAGE_NAME):$(IMAGE_TAG)

docker-compose-up:
	docker-compose up --build

docker-compose-down:
	docker-compose down

docker-compose-logs:
	docker-compose logs -f

# Kubernetes targets
k8s-apply:
	kubectl apply -f k8s/deployment.yaml

k8s-delete:
	kubectl delete -f k8s/deployment.yaml --ignore-not-found=true

k8s-deploy: k8s-apply
	kubectl rollout status deployment/playwright-tests --timeout=300s

k8s-logs:
	kubectl logs -l app=playwright-tests -f

k8s-pods:
	kubectl get pods -l app=playwright-tests

k8s-describe:
	kubectl describe deployment playwright-tests

k8s-port-forward:
	kubectl port-forward svc/playwright-tests-svc 8080:80

# Helm targets
helm-install:
	helm install playwright-tests $(HELM_CHART) \
		--namespace default \
		--create-namespace \
		--values $(HELM_CHART)/values.yaml

helm-upgrade:
	helm upgrade playwright-tests $(HELM_CHART) \
		--namespace default \
		--values $(HELM_CHART)/values.yaml \
		--install

helm-uninstall:
	helm uninstall playwright-tests --namespace default

helm-template:
	helm template playwright-tests $(HELM_CHART) --debug

helm-lint:
	helm lint $(HELM_CHART)

# Utility targets
browsers-install:
	mvn exec:java -Dexec.mainClass="com.qa.utils.PlaywrightRunner" -Dexec.args="install"

report:
	@echo "Opening test report..."
	@if [ -d "test-output" ]; then \
		firefox test-output/index.html 2>/dev/null || \
		open test-output/index.html 2>/dev/null || \
		echo "Open test-output/index.html manually"; \
	fi

coverage:
	@echo "Coverage Insights:"
	@cat src/test/resources/memory/testedModules.json || echo "Run tests first"

# Development targets
dev:
	@echo "Starting development mode..."
	mvn test -Dheadless=false

dev-remote:
	@echo "Starting with VATECH remote..."
	BASE_URL=https://work-1-scnsehrsrjixrdrn.prod-runtime.all-hands.dev:12000 \
	mvn test -Dheadless=false

# CI targets
ci-test:
	mvn test -DCI=true -Dheadless=true

ci-docker:
	docker-compose --profile ci up --build --abort-on-container-exit

# Quality checks
check:
	mvn checkstyle:check spotbugs:check

# Help
.DEFAULT_GOAL := help