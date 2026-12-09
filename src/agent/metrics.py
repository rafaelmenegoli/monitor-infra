import socket
import time

import psutil


def collect() -> dict:
    net = psutil.net_io_counters()
    return {
        "host": socket.gethostname(),
        "cpu_percent": psutil.cpu_percent(interval=1),
        "mem_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage("/").percent,
        "net_sent_bytes": net.bytes_sent,
        "net_recv_bytes": net.bytes_recv,
        "timestamp": time.time(),
    }


if __name__ == "__main__":
    print(collect())