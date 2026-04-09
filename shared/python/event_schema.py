from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any
from datetime import datetime, timezone
import uuid


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4()}"


@dataclass
class Resource:
    type: str
    name: str
    region: str
    account_id: str


@dataclass
class Signal:
    source_type: str
    alarm_name: Optional[str] = None
    metric_name: Optional[str] = None
    namespace: Optional[str] = None
    threshold: Optional[float] = None
    observed_value: Optional[float] = None


@dataclass
class IncidentDetectedDetail:
    incident_id: str
    correlation_id: str
    severity: str
    producer: str
    category: str
    summary: str
    resource: Dict[str, Any]
    signal: Dict[str, Any]
    raw_event_ref: Optional[str]
    detected_at: str


def build_incident_detected_event(
    severity: str,
    producer: str,
    category: str,
    summary: str,
    resource: Resource,
    signal: Signal,
    raw_event_ref: Optional[str] = None,
    correlation_id: Optional[str] = None,
) -> Dict[str, Any]:
    incident_id = new_id("inc")
    correlation_id = correlation_id or new_id("corr")

    detail = IncidentDetectedDetail(
        incident_id=incident_id,
        correlation_id=correlation_id,
        severity=severity,
        producer=producer,
        category=category,
        summary=summary,
        resource=asdict(resource),
        signal=asdict(signal),
        raw_event_ref=raw_event_ref,
        detected_at=utc_now(),
    )

    return {
        "Source": "devops.incident",
        "DetailType": "incident.detected",
        "EventBusName": "incident-bus",
        "Detail": __import__("json").dumps(asdict(detail)),
    }