import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "web_dashboard"))
import app as dashboard  # noqa: E402


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(dashboard, "__file__", str(tmp_path / "app.py"))
    client = dashboard.app.test_client()
    client.queue = tmp_path / "commands.json"
    return client


@pytest.mark.parametrize("command", [
    {"sensor": "gps", "action": "toggle", "value": True},
    {"sensor": "lidar", "action": "mode", "value": "ghost"},
    {"sensor": "camera", "action": "intensity", "value": "75"},
    {"sensor": "gps", "action": "lat_offset", "value": "0.0002"},
])
def test_valid_commands_are_queued(client, command):
    assert client.post("/api/command", json=command).status_code == 200
    assert json.loads(client.queue.read_text()) == [command]


@pytest.mark.parametrize("command", [
    None, [], "x", {}, {"sensor": "radar", "action": "toggle", "value": True},
    {"sensor": "gps", "action": "toggle", "value": "yes"},
    {"sensor": "lidar", "action": "mode", "value": "offset"},
    {"sensor": "camera", "action": "intensity", "value": 5000},
    {"sensor": "camera", "action": "intensity", "value": "nan"},
    {"sensor": "camera", "action": "lat_offset", "value": 0.1},
    {"sensor": "gps", "action": "drift", "value": None},
])
def test_other_commands_are_refused(client, command):
    assert client.post("/api/command", json=command).status_code == 400
    assert not client.queue.exists()
