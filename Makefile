# Telemetry Lab in a Box - Makefile
# Quick commands for Docker Compose management

.PHONY: up down logs clean status help

# Default target
help:
	@echo "Telemetry Lab in a Box - Available Commands:"
	@echo "  make up     - Start all services"
	@echo "  make down   - Stop all services"
	@echo "  make logs   - View service logs"
	@echo "  make status - Show service status"
	@echo "  make clean  - Remove all containers and volumes"
	@echo "  make help   - Show this help message"

# Start all services
up:
	@echo "🚀 Starting Telemetry Lab..."
	docker-compose up -d
	@echo "✅ Lab is running!"
	@echo "📊 Grafana: http://localhost:3000 (admin/admin)"
	@echo "🔧 Node-RED: http://localhost:1880"
	@echo "📡 MQTT: localhost:1883"

# Stop all services
down:
	@echo "🛑 Stopping Telemetry Lab..."
	docker-compose down
	@echo "✅ Lab stopped!"

# View logs
logs:
	docker-compose logs -f

# Show service status
status:
	docker-compose ps

# Clean up everything
clean:
	@echo "🧹 Cleaning up containers and volumes..."
	docker-compose down -v --remove-orphans
	docker system prune -f
	@echo "✅ Cleanup complete!"

# Start simulator
sim:
	@echo "📡 Starting sensor simulator..."
	cd sim && python publisher.py