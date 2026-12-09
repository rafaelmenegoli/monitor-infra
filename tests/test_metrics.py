from src.agent.metrics import collect


def test_collect_returns_expected_fields():
    metric = collect()
    expected = {
        "host",
        "cpu_percent",
        "mem_percent",
        "disk_percent",
        "net_sent_bytes",
        "net_recv_bytes",
        "timestamp",
    }
    assert expected <= metric.keys()
    assert 0 <= metric["cpu_percent"] <= 100
