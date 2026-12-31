import inspect

import pytest
from drive import Drive, config
import resilience_engine

ATTACKS = [("GPS", "gps", m) for m in ("offset", "drift", "noise")] \
        + [("LIDAR", "lidar", m) for m in ("shift", "ghost", "blind")] \
        + [("CAMERA", "camera", m) for m in ("blinding", "noise", "freeze")]
SAFE = {"gps": None, "lidar": None, "camera": None}


@pytest.fixture
def attack(monkeypatch):
    def start(sensor, mode, intensity=50):
        monkeypatch.setattr(config, f"ENABLE_{sensor}_SPOOFING", True)
        monkeypatch.setattr(config, f"{sensor}_SPOOF_MODE", mode)
        monkeypatch.setattr(config, f"{sensor}_SPOOF_INTENSITY", intensity)
    start.stop = lambda sensor: monkeypatch.setattr(config, f"ENABLE_{sensor}_SPOOFING", False)
    return start


@pytest.mark.parametrize("car_distance", [None, 12.0])
def test_normal_driving_raises_no_alarm(car_distance):
    drive = Drive(car_distance)
    for motion in ({}, {"turn": 0.6}, {"speed": 0.0}, {"speed": 0.0}, {"speed": 12.0, "turn": -0.4}):
        for _ in range(80):
            assert drive.tick(**motion) == (False, "SAFE")


@pytest.mark.parametrize("sensor, key, mode", ATTACKS)
def test_each_attack_is_found_within_half_a_second_and_blamed_on_the_right_sensor(attack, sensor, key, mode):
    drive = Drive()
    assert drive.run(3) == SAFE
    attack(sensor, mode)
    found = drive.run(0.5)
    assert found[key]
    assert {k: v for k, v in found.items() if k != key} == {k: None for k in SAFE if k != key}


@pytest.mark.parametrize("sensor, key, mode", ATTACKS)
def test_trust_returns_after_the_attack_stops(attack, sensor, key, mode):
    drive = Drive()
    drive.run(3)
    attack(sensor, mode)
    assert drive.run(10, turn=0.1)[key]
    attack.stop(sensor)
    assert drive.run(3, turn=0.1) == SAFE


def test_a_real_car_ahead_is_not_mistaken_for_a_ghost():
    drive = Drive(car_distance=8.0)
    assert drive.run(5) == SAFE


def test_two_attacks_start_the_safe_stop(attack):
    drive = Drive()
    drive.run(3)
    attack("GPS", "offset")
    attack("CAMERA", "blinding")
    drive.run(0.5)
    pull_over, message = drive.tick()
    assert pull_over and "PULLING OVER" in message
    assert drive.engine.anomaly_status.startswith("CRITICAL")


def test_the_engine_does_not_read_the_attack_flags():
    code = inspect.getsource(resilience_engine).split('"""', 2)[2]
    assert "spoofing_active" not in code and ".mode" not in code
