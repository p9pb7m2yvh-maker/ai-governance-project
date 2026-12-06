"""Audit logging of AI-related events (JSON lines, timestamp + event type)."""
import json
import os
import re
from datetime import datetime, timezone

LOG_FILE = os.environ.get("AUDIT_LOG_FILE", "logs/audit.log")

REQUEST_RECEIVED = "USER_REQUEST_RECEIVED"
PII_MASKED = "PII_DETECTED_AND_MASKED"
HUMAN_REVIEW_REQUESTED = "HUMAN_REVIEW_REQUESTED"
AI_RESPONSE_GENERATED = "AI_RESPONSE_GENERATED"
GOVERNANCE_CONTROL_TRIGGERED = "GOVERNANCE_CONTROL_TRIGGERED"

SENSITIVE_KEYS = {"password", "passwd", "token", "api_key", "apikey", "secret", "authorization"}
_SECRET_RE = re.compile(r"(?i)\b(password|passwd|token|api[_-]?key|secret)\b\s*[:=]\s*\S+")


def _sanitize(value):
    if isinstance(value, str):
        return _SECRET_RE.sub(lambda m: f"{m.group(1)}=[REDACTED]", value)
    return value


def log_event(event_type: str, details: dict | None = None, log_file: str | None = None) -> dict:
    """Append one event to the log. Sensitive keys/values are never written."""
    clean = {}
    for k, v in (details or {}).items():
        clean[k] = "[REDACTED]" if k.lower() in SENSITIVE_KEYS else _sanitize(v)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "event_type": event_type,
        "details": clean,
    }
    path = log_file or LOG_FILE
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def read_events(log_file: str | None = None) -> list:
    path = log_file or LOG_FILE
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]
