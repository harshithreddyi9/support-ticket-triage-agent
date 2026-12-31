import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from fastapi.testclient import TestClient
from sqlalchemy import inspect

from triage_agent.api import create_app
from triage_agent.db import create_session_factory


class DatabaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_url = f"sqlite:///{Path(self.temp_dir.name) / 'triage-test.db'}"

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_tables_created(self) -> None:
        session_factory = create_session_factory(self.database_url)
        engine = session_factory.kw["bind"]
        tables = set(inspect(engine).get_table_names())
        self.assertIn("tickets", tables)
        self.assertIn("audit_events", tables)

    def test_ticket_survives_app_restart(self) -> None:
        first_client = TestClient(create_app(database_url=self.database_url))
        created = first_client.post(
            "/tickets",
            json={
                "subject": "Charged twice",
                "message": "I was charged twice and need a refund for the duplicate payment.",
                "customer_email": "ant@example.com",
            },
        )
        self.assertEqual(created.status_code, 201)
        ticket_id = created.json()["id"]

        approved = first_client.post(f"/tickets/{ticket_id}/decision", json={"decision": "approve"})
        self.assertEqual(approved.json()["status"], "approved")

        # A brand-new app instance against the same database simulates a restart.
        second_client = TestClient(create_app(database_url=self.database_url))
        fetched = second_client.get(f"/tickets/{ticket_id}")
        self.assertEqual(fetched.status_code, 200)
        self.assertEqual(fetched.json()["status"], "approved")
        self.assertEqual(fetched.json()["category"], "billing")

        listed = second_client.get("/tickets", params={"status": "approved"})
        self.assertEqual(len(listed.json()), 1)

        audit = second_client.get(f"/tickets/{ticket_id}/audit")
        events = [entry["event"] for entry in audit.json()]
        self.assertEqual(events, ["ticket_triaged", "human_decision"])


if __name__ == "__main__":
    unittest.main()
