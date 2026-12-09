import os
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.db.models import AlertRecord, MetricRecord

THRESHOLDS = {
    "cpu_percent": float(os.getenv("CPU_LIMIT", "80")),
    "mem_percent": float(os.getenv("MEM_LIMIT", "85")),
    "disk_percent": float(os.getenv("DISK_LIMIT", "90")),
}
COOLDOWN = timedelta(minutes=5)


def check_alerts(db: Session, record: MetricRecord) -> list[AlertRecord]:
    now = datetime.now(timezone.utc)
    created: list[AlertRecord] = []

    for metric, limit in THRESHOLDS.items():
        value = getattr(record, metric)
        if value < limit:
            continue

        recent = db.scalars(
            select(AlertRecord)
            .where(
                AlertRecord.host == record.host,
                AlertRecord.metric == metric,
                AlertRecord.created_at > now - COOLDOWN,
            )
            .limit(1)
        ).first()
        if recent:
            continue

        alert = AlertRecord(
            host=record.host,
            metric=metric,
            value=value,
            threshold=limit,
            created_at=now,
        )
        db.add(alert)
        created.append(alert)

    if created:
        db.commit()
    return created