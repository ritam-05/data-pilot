.PHONY: help verify setup up down clean

# Default shell
SHELL := /bin/bash

help: ## Show this help message
	@echo "DataPilot Developer Commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

verify: ## Verify system dependencies
	@bash ./scripts/verify_deps.sh

setup: verify ## Initial project setup
	@echo "Setting up DataPilot..."
	@cp -n .env.example .env || true
	@echo "Setup complete. Please update .env with your Supabase credentials."

up: ## Start local infrastructure (ChromaDB)
	docker-compose up -d

down: ## Stop local infrastructure
	docker-compose down

clean: ## Remove temporary files, caches, and spark warehouse
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	rm -rf spark-warehouse metastore_db derby.log chroma_data
	@echo "Cleaned environment."