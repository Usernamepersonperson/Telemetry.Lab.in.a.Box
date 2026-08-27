# 🏭 Telemetry Lab in a Box

[![CI](https://github.com/USERNAME/Telemetry.Lab.in.a.Box/workflows/Telemetry%20Lab%20CI/badge.svg)](https://github.com/USERNAME/Telemetry.Lab.in.a.Box/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Deutsch 🇩🇪

> **Vollständige IIoT-Telemetrie-Pipeline in Docker Compose** - Demonstriert KI-unterstützte Entwicklungsfähigkeiten für professionelle Infrastrukturlösungen.

Spiegelt reale industrielle Datenflüsse (Aartesys-Stil) mit sicherheitsorientiertem Ansatz und produktionsreifer Architektur wider.

### Architekturübersicht
**Datenfluss**: MQTT (Mosquitto) → InfluxDB → Grafana + Optionale Node-RED Alarme

### Schnellstart
```bash
# Labor starten
make up

# Logs anzeigen
make logs

# Labor stoppen
make down
```

### Komponenten
- **MQTT Broker**: Mosquitto mit Authentifizierung
- **Datenbank**: InfluxDB für Zeitreihendaten
- **Visualisierung**: Grafana Dashboards
- **Simulator**: Python Sensor-Simulator (paho-mqtt)
- **Alarme**: Node-RED Flow (optional)

### Sicherheitsfeatures
- MQTT Broker Authentifizierung/TLS
- Umgebungsbasierte Geheimnisse
- Netzwerkisolation
- Audit-Trail-Protokollierung

### Demo-Zweck
**Zeigt KI-unterstützte Entwicklungsfähigkeiten für Arbeitgeber:**
- ✅ Professionelle Projektstruktur (bmmadd-Methodik)
- ✅ Infrastructure as Code mit Docker Compose
- ✅ Sicherheitsorientierte IIoT-Implementierung
- ✅ Produktionsreife Dokumentation
- ✅ CI/CD-Automatisierung
- ✅ Realitätsnahe Telemetrie-Architektur

---

## English 🇺🇸

> **Complete IIoT telemetry pipeline in Docker Compose** - Demonstrates AI-assisted development capabilities for professional infrastructure solutions.

Mirrors real-world industrial data flows (Aartesys-style) with security-first approach and production-ready architecture.

### Architecture Overview
**Data Flow**: MQTT (Mosquitto) → InfluxDB → Grafana + Optional Node-RED alerts

### Quick Start
```bash
# Start the lab
make up

# View logs
make logs

# Stop the lab
make down
```

### Components
- **MQTT Broker**: Mosquitto with authentication
- **Database**: InfluxDB for time-series data
- **Visualization**: Grafana dashboards
- **Simulator**: Python sensor simulator (paho-mqtt)
- **Alerts**: Node-RED flow (optional)

### Security Features
- MQTT broker authentication/TLS
- Environment-based secrets
- Network isolation
- Audit trail logging

### Demo Purpose
**Showcases AI-assisted development skills for employers:**
- ✅ Professional project structure (bmmadd methodology)
- ✅ Infrastructure as Code with Docker Compose
- ✅ Security-first IIoT implementation
- ✅ Production-ready documentation
- ✅ CI/CD automation
- ✅ Real-world telemetry architecture

---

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

## 🚀 Quick Demo

```bash
# Clone and start
git clone https://github.com/USERNAME/Telemetry.Lab.in.a.Box.git
cd Telemetry.Lab.in.a.Box
cp .env.example .env
make up

# Run simulator
cd sim && pip install -r requirements.txt && python publisher.py

# Access dashboards
# Grafana: http://localhost:3000 (admin/admin)
# Node-RED: http://localhost:1880
```

## 🏗️ Tech Stack

- **MQTT**: Eclipse Mosquitto (message broker)
- **Database**: InfluxDB 2.7 (time-series)
- **Visualization**: Grafana (dashboards)
- **Processing**: Node-RED (alerts)
- **Bridge**: Telegraf (data pipeline)
- **Simulator**: Python + paho-mqtt
- **Orchestration**: Docker Compose
## Quick Start

1. Bootstrap is auto-applied via global profile.
2. Run validation: bash scripts/validate.sh all
3. Push to GitHub to enable cron workflows.

