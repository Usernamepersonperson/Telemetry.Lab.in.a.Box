"""Simulator payload contract: what Telegraf and the dashboards rely on."""

import sys
from datetime import datetime
from pathlib import Path

import pytest

pytest.importorskip("paho.mqtt.client")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sim"))

import publisher  # noqa: E402


@pytest.fixture
def simulator():
    return publisher.TelemetrySensorSimulator()


def test_importing_the_module_is_enough_to_generate_data(simulator):
    # regression: `math` used to be imported only under __main__
    for sensor in simulator.sensors:
        simulator.generate_sensor_data(sensor)


def test_values_stay_inside_the_configured_range(simulator):
    for sensor in simulator.sensors:
        for _ in range(200):
            value = simulator.generate_sensor_data(sensor)["value"]
            assert sensor.min_value <= value <= sensor.max_value


def test_payload_has_the_fields_the_pipeline_reads(simulator):
    data = simulator.generate_sensor_data(simulator.sensors[0])
    assert {"sensor_id", "sensor_type", "location", "value", "unit", "timestamp", "quality"} <= data.keys()
    assert isinstance(data["value"], float)
    assert data["timestamp"].endswith("Z")
    datetime.fromisoformat(data["timestamp"][:-1])  # RFC 3339 timestamp, which telegraf parses


def test_credentials_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("MQTT_USERNAME", "lab-user")
    monkeypatch.setenv("MQTT_HOST", "broker.test")
    sim = publisher.TelemetrySensorSimulator()
    assert (sim.mqtt_username, sim.mqtt_host) == ("lab-user", "broker.test")
