"""Static wiring checks: the pieces of the lab must agree with each other.

These run without Docker. They catch the failures that used to make
`make up` come up broken: a broker with no password file, a Grafana with no
datasource, dashboards whose queries name measurements nobody writes.
"""

import json
import re
import sys
from pathlib import Path

import pytest

yaml = pytest.importorskip("yaml")

ROOT = Path(__file__).resolve().parents[1]
COMPOSE = yaml.safe_load((ROOT / "docker-compose.yml").read_text(encoding="utf-8"))
SERVICES = COMPOSE["services"]
TELEGRAF = (ROOT / "docker" / "telegraf" / "telegraf.conf").read_text(encoding="utf-8")
MOSQUITTO = (ROOT / "docker" / "mosquitto" / "config" / "mosquitto.conf").read_text(encoding="utf-8")
DASHBOARD = json.loads((ROOT / "grafana" / "dashboards" / "telemetry-dashboard.json").read_text(encoding="utf-8"))
DATASOURCE = yaml.safe_load(
    (ROOT / "grafana" / "provisioning" / "datasources" / "influxdb.yml").read_text(encoding="utf-8"))


def test_broker_password_file_is_created_before_the_broker_starts():
    password_file = re.search(r"^password_file\s+(\S+)", MOSQUITTO, re.M).group(1)
    init = SERVICES["mosquitto-init"]
    assert password_file in " ".join(init["command"])
    assert SERVICES["mosquitto"]["depends_on"]["mosquitto-init"]["condition"] == "service_completed_successfully"
    volume = password_file.rsplit("/", 1)[0]
    for name in ("mosquitto-init", "mosquitto"):
        assert any(volume in v for v in SERVICES[name]["volumes"]), f"{name} must mount {volume}"


def test_anonymous_mqtt_access_stays_off():
    assert re.search(r"^allow_anonymous\s+false", MOSQUITTO, re.M)


def test_no_credentials_hardcoded_in_telegraf_conf():
    for key in ("username", "password", "token"):
        value = re.search(rf'^\s*{key}\s*=\s*"([^"]*)"', TELEGRAF, re.M).group(1)
        assert value.startswith("${"), f"telegraf {key} must come from the environment"


def test_every_env_var_telegraf_reads_is_passed_by_compose():
    wanted = set(re.findall(r"\$\{(\w+)\}", TELEGRAF))
    passed = {e.split("=", 1)[0] for e in SERVICES["telegraf"]["environment"]}
    assert wanted <= passed, wanted - passed


def test_grafana_datasource_env_vars_are_passed_by_compose():
    wanted = set(re.findall(r"\$\{(\w+)\}", json.dumps(DATASOURCE)))
    passed = {e.split("=", 1)[0] for e in SERVICES["grafana"]["environment"]}
    assert wanted <= passed, wanted - passed


def test_grafana_mounts_exist_in_the_repo():
    for mount in SERVICES["grafana"]["volumes"]:
        host = mount.split(":", 1)[0]
        if host.startswith("./"):
            assert (ROOT / host).is_dir(), f"{host} is mounted but missing"


def test_dashboard_is_provisionable_and_points_at_the_provisioned_datasource():
    assert "panels" in DASHBOARD, "file provisioning needs the bare dashboard, not the API export wrapper"
    uid = DATASOURCE["datasources"][0]["uid"]
    for panel in DASHBOARD["panels"]:
        assert panel["datasource"]["uid"] == uid
        for target in panel["targets"]:
            assert target.get("query", "").strip(), f"{panel['title']} has an empty query"


def test_dashboard_only_queries_measurements_the_simulator_publishes():
    pytest.importorskip("paho.mqtt.client")
    sys.path.insert(0, str(ROOT / "sim"))
    import publisher

    published = {s.sensor_type for s in publisher.TelemetrySensorSimulator().sensors}
    queried = set()
    for panel in DASHBOARD["panels"]:
        for target in panel["targets"]:
            queried |= set(re.findall(r'_measurement == "(\w+)"', target["query"]))
    assert queried and queried <= published, queried - published
    allowed = set(re.search(r"sensor_type = \[(.*?)\]", TELEGRAF).group(1).replace('"', "").split(", "))
    assert published <= allowed, "telegraf tagpass would drop: %s" % (published - allowed)
