VALID = {
    "host": "teste",
    "cpu_percent": 10.5,
    "mem_percent": 40.2,
    "disk_percent": 55.0,
    "net_sent_bytes": 1000,
    "net_recv_bytes": 2000,
    "timestamp": 1796755497.5,
}


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_post_and_list_metric(client):
    assert client.post("/metrics", json=VALID).status_code == 201
    data = client.get("/metrics").json()
    assert len(data) == 1
    assert data[0]["host"] == "teste"


def test_invalid_metric_returns_422(client):
    bad = {**VALID, "cpu_percent": "abc"}
    assert client.post("/metrics", json=bad).status_code == 422


def test_filter_by_host(client):
    client.post("/metrics", json=VALID)
    client.post("/metrics", json={**VALID, "host": "outro"})
    data = client.get("/metrics", params={"host": "outro"}).json()
    assert [m["host"] for m in data] == ["outro"]


def test_normal_values_create_no_alert(client):
    client.post("/metrics", json=VALID)
    assert client.get("/alerts").json() == []


def test_high_cpu_creates_single_alert(client):
    high = {**VALID, "cpu_percent": 95.0}
    client.post("/metrics", json=high)
    client.post("/metrics", json=high)
    alerts = client.get("/alerts").json()
    assert len(alerts) == 1
    assert alerts[0]["metric"] == "cpu_percent"
