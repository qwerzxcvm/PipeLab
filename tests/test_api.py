from fastapi.testclient import TestClient

from app.main import TRIALS, app


client = TestClient(app)


def setup_function():
    TRIALS.clear()


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_create_trial_pass():
    payload = {
        "material_code": "PE100-A",
        "process": {
            "zone_temp_c": [185, 190, 195, 200],
            "screw_speed_rpm": 42,
            "vacuum_kpa": -0.06,
            "haul_off_speed_mpm": 2.8,
        },
        "tests": {
            "ring_stiffness_kn_m2": 9.1,
            "hydrostatic_test_h": 170,
            "impact_pass_rate": 0.95,
            "wall_thickness_mm": 12.2,
            "target_wall_thickness_mm": 12.0,
        },
    }

    resp = client.post("/trials", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert body["id"] == 1
    assert body["verdict"] == "pass"
    assert body["score"] >= 85


def test_create_trial_fail_and_stats():
    payload = {
        "material_code": "PVC-B",
        "process": {
            "zone_temp_c": [150, 160, 165],
            "screw_speed_rpm": 25,
            "vacuum_kpa": -0.02,
            "haul_off_speed_mpm": 1.2,
        },
        "tests": {
            "ring_stiffness_kn_m2": 6.5,
            "hydrostatic_test_h": 120,
            "impact_pass_rate": 0.7,
            "wall_thickness_mm": 10.5,
            "target_wall_thickness_mm": 12.0,
        },
    }

    resp = client.post("/trials", json=payload)
    assert resp.status_code == 200
    assert resp.json()["verdict"] == "fail"

    stats = client.get("/stats")
    assert stats.status_code == 200
    assert stats.json()["total_trials"] == 1
    assert stats.json()["fail_rate"] == 1.0
