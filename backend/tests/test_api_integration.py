"""API integration tests for EquipPulse FastAPI endpoints."""

from datetime import date, timedelta


def test_health_and_metrics_endpoints(client):
    health = client.get("/health")
    assert health.status_code == 200
    body = health.json()
    assert body["status"] == "healthy"
    assert body["database"] == "connected"

    metrics = client.get("/metrics")
    assert metrics.status_code == 200
    assert "equippulse_http_requests_total" in metrics.text


def test_auth_login_and_rbac(client):
    bad = client.post(
        "/api/auth/login",
        json={"email": "admin@equippulse.demo", "password": "wrong"},
    )
    assert bad.status_code == 401

    good = client.post(
        "/api/auth/login",
        json={"email": "engineer@equippulse.demo", "password": "Engineer@123"},
    )
    assert good.status_code == 200
    assert good.json()["user"]["role"] == "maintenance_engineer"


def test_dashboard_summary_and_seeded_equipment(client, auth_headers):
    summary_resp = client.get("/api/dashboard/summary", headers=auth_headers)
    assert summary_resp.status_code == 200
    summary = summary_resp.json()
    assert summary["total_equipment"] >= 30
    assert len(summary["site_summary"]) == 3

    eq_resp = client.get("/api/equipment?site=Chennai", headers=auth_headers)
    assert eq_resp.status_code == 200
    assert eq_resp.json()["total"] >= 10


def test_equipment_crud_and_telemetry_simulation(client, auth_headers):
    create_resp = client.post(
        "/api/equipment",
        headers=auth_headers,
        json={
            "equipment_code": "EQ-TEST-999",
            "name": "Test Crawler Crane",
            "category": "Crane",
            "manufacturer": "Liebherr",
            "model": "LR 1100",
            "site": "Chennai",
            "purchase_date": "2024-01-15",
            "operating_hours": 150.0,
            "status": "Operational",
            "utilization_pct": 80.0,
        },
    )
    assert create_resp.status_code == 201
    eq_id = create_resp.json()["id"]

    sim_resp = client.post(
        f"/api/telemetry/simulate/{eq_id}",
        headers=auth_headers,
        json={"anomaly_mode": "critical"},
    )
    assert sim_resp.status_code == 200
    assert sim_resp.json()["evaluation_status"] == "Critical"

    health_resp = client.get(f"/api/health-monitoring/{eq_id}", headers=auth_headers)
    assert health_resp.status_code == 200
    assert len(health_resp.json()["history"]) >= 1

    del_resp = client.delete(f"/api/equipment/{eq_id}", headers=auth_headers)
    assert del_resp.status_code == 204


def test_maintenance_and_alerts_workflow(client, auth_headers):
    eq_resp = client.get("/api/equipment?page_size=1", headers=auth_headers)
    eq_id = eq_resp.json()["items"][0]["id"]

    wo_resp = client.post(
        "/api/maintenance",
        headers=auth_headers,
        json={
            "equipment_id": eq_id,
            "maintenance_type": "Preventive Service",
            "description": "Integration test scheduled check",
            "assigned_engineer": "Karthik Subramanian",
            "priority": "Medium",
            "scheduled_date": (date.today() + timedelta(days=3)).isoformat(),
        },
    )
    assert wo_resp.status_code == 201
    wo_id = wo_resp.json()["id"]

    comp_resp = client.post(f"/api/maintenance/{wo_id}/complete", headers=auth_headers)
    assert comp_resp.status_code == 200
    assert comp_resp.json()["status"] == "Completed"

    alerts_resp = client.get("/api/alerts", headers=auth_headers)
    assert alerts_resp.status_code == 200
    alerts = alerts_resp.json()
    assert len(alerts) > 0
    first_alert_id = alerts[0]["id"]

    ack_resp = client.post(f"/api/alerts/{first_alert_id}/acknowledge", headers=auth_headers)
    assert ack_resp.status_code == 200
