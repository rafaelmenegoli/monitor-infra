from collections.abc import Iterator
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.db.database import SessionLocal
from src.api.alerts import check_alerts
from src.db.models import AlertRecord, MetricRecord

app = FastAPI(title="Monitor Infra")


class MetricIn(BaseModel):
    host: str
    cpu_percent: float
    mem_percent: float
    disk_percent: float
    net_sent_bytes: int
    net_recv_bytes: int
    timestamp: float


class MetricOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    host: str
    cpu_percent: float
    mem_percent: float
    disk_percent: float
    net_sent_bytes: int
    net_recv_bytes: int
    collected_at: datetime

class AlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    host: str
    metric: str
    value: float
    threshold: float
    created_at: datetime

def get_db() -> Iterator[Session]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/metrics", status_code=201)
def receive_metric(metric: MetricIn, db: Session = Depends(get_db)):
    record = MetricRecord(
        host=metric.host,
        cpu_percent=metric.cpu_percent,
        mem_percent=metric.mem_percent,
        disk_percent=metric.disk_percent,
        net_sent_bytes=metric.net_sent_bytes,
        net_recv_bytes=metric.net_recv_bytes,
        collected_at=datetime.fromtimestamp(metric.timestamp, tz=timezone.utc),
    )
    db.add(record)
    db.commit()
    db.refresh(record),     check_alerts(db, record)    
        
    return {"id": record.id}


@app.get("/metrics", response_model=list[MetricOut])
def list_metrics(
    limit: int = Query(20, ge=1, le=500),
    host: str | None = None,
    db: Session = Depends(get_db),
):
    stmt = select(MetricRecord).order_by(MetricRecord.collected_at.desc()).limit(limit)
    if host:
        stmt = stmt.where(MetricRecord.host == host)
    return db.scalars(stmt).all()


@app.get("/alerts", response_model=list[AlertOut])
def list_alerts(
    limit: int = Query(20, ge=1, le=500),
    db: Session = Depends(get_db),
):
    stmt = select(AlertRecord).order_by(AlertRecord.created_at.desc()).limit(limit)
    return db.scalars(stmt).all()