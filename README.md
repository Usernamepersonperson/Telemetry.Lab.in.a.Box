# Telemetry Lab in a Box

Complete telemetry data pipeline demonstration using Docker Compose. Mirrors Aartesys' data flow architecture for instant demo value.

## Architecture Overview

**Data Flow**: MQTT (Mosquitto) → InfluxDB → Grafana + Optional Node-RED alerts

## Quick Start

```bash
# Start the lab
make up

# View logs
make logs

# Stop the lab
make down
```

## Components

- **MQTT Broker**: Mosquitto with authentication
- **Database**: InfluxDB for time-series data
- **Visualization**: Grafana dashboards
- **Simulator**: Python sensor simulator (paho-mqtt)
- **Alerts**: Node-RED flow (optional)

## Security Features

- MQTT broker authentication/TLS
- Environment-based secrets
- Network isolation
- Audit trail logging

## Documentation

- [Setup Guide](docs/setup-guide.md)
- [Architecture](docs/architecture.md)
- [Security Guidelines](docs/security-guidelines.md)

## Deliverables

✅ `docker-compose.yml` - Main orchestration  
✅ `README.md` - This file  
✅ `/sim/publisher.py` - Python MQTT sensor simulator  
✅ `/flows/flow.json` - Node-RED flow configuration  
✅ Grafana dashboard JSON export  
✅ `Makefile` - Automation commands (up|down|logs)  

## Demo Purpose

This project demonstrates AI-assisted IDE development capabilities for potential employers, showcasing:
- Professional project structure
- Infrastructure as Code practices
- Security-first approach
- Complete documentation
- Automated workflows