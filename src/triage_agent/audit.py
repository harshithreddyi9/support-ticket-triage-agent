"""Append-only audit log stored as JSON Lines."""

import json
from pathlib import Path
from typing import Any

from .models import utc_now


class AuditLog:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def record(self, event: str, details: dict[str, Any]) -> None:
        entry = {"time": utc_now(), "event": event, "details": details}
        with self.path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(entry) + "\n")

    def read_all(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        return [
            json.loads(line)
            for line in self.path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]


class DbAuditLog:
    """Audit log stored in the audit_events database table (v0.3).

    Same record/read_all interface as the file AuditLog, so the
    workflow service does not change.
    """

    def __init__(self, session_factory) -> None:
        self.session_factory = session_factory

    def record(self, event: str, details: dict[str, Any]) -> None:
        from .db_models import AuditEventRecord

        with self.session_factory() as session:
            session.add(
                AuditEventRecord(
                    ticket_id=str(details.get("ticket_id", "")),
                    event=event,
                    details=details,
                )
            )
            session.commit()

    def read_all(self) -> list[dict[str, Any]]:
        from sqlalchemy import select

        from .db_models import AuditEventRecord

        with self.session_factory() as session:
            records = session.scalars(
                select(AuditEventRecord).order_by(AuditEventRecord.id)
            ).all()
            return [
                {
                    "time": record.created_at.isoformat(),
                    "event": record.event,
                    "details": record.details,
                }
                for record in records
            ]
