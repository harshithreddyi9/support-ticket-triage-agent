import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from fastapi.testclient import TestClient

from triage_agent.api import create_app
from triage_agent.service import TriageService


class ApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        service = TriageService(
            PROJECT_ROOT / "knowledge_base",
            Path(self.temp_dir.name) / "audit.jsonl",
        )
        self.client = TestClient(create_app(service=service))

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def create_ticket(self) -> dict:
        response = self.client.post(
            "/tickets",
            json={
                "subject": "Charged twice",
                "message": "I was charged twice and need a refund for the duplicate payment.",
                "customer_email": "ant@example.com",
            },
        )
        self.assertEqual(response.status_code, 201)
        return response.json()

    def test_health(self) -> None:
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_create_list_and_get_ticket(self) -> None:
        created = self.create_ticket()
        self.assertEqual(created["category"], "billing")
        self.assertEqual(created["priority"], "high")
        self.assertEqual(created["status"], "awaiting_approval")
        self.assertIn("Billing and Refunds", created["knowledge_sources"])

        listed = self.client.get("/tickets")
        self.assertEqual(len(listed.json()), 1)

        fetched = self.client.get(f"/tickets/{created['id']}")
        self.assertEqual(fetched.status_code, 200)
        self.assertEqual(fetched.json()["id"], created["id"])

    def test_approve_then_second_decision_conflicts(self) -> None:
        created = self.create_ticket()
        approved = self.client.post(f"/tickets/{created['id']}/decision", json={"decision": "approve"})
        self.assertEqual(approved.status_code, 200)
        self.assertEqual(approved.json()["status"], "approved")

        again = self.client.post(f"/tickets/{created['id']}/decision", json={"decision": "reject"})
        self.assertEqual(again.status_code, 409)

    def test_edit_requires_edited_reply(self) -> None:
        created = self.create_ticket()
        response = self.client.post(f"/tickets/{created['id']}/decision", json={"decision": "edit"})
        self.assertEqual(response.status_code, 422)

        edited = self.client.post(
            f"/tickets/{created['id']}/decision",
            json={"decision": "edit", "edited_reply": "Hello, we have refunded the duplicate charge."},
        )
        self.assertEqual(edited.status_code, 200)
        self.assertEqual(edited.json()["status"], "approved_after_edit")

    def test_validation_and_not_found(self) -> None:
        invalid = self.client.post(
            "/tickets",
            json={"subject": "Hi", "message": "short", "customer_email": "not-an-email"},
        )
        self.assertEqual(invalid.status_code, 422)

        missing = self.client.get("/tickets/doesnotexist")
        self.assertEqual(missing.status_code, 404)

    def test_audit_trail(self) -> None:
        created = self.create_ticket()
        self.client.post(f"/tickets/{created['id']}/decision", json={"decision": "approve"})
        audit = self.client.get(f"/tickets/{created['id']}/audit")
        self.assertEqual(audit.status_code, 200)
        events = [entry["event"] for entry in audit.json()]
        self.assertEqual(events, ["ticket_triaged", "human_decision"])


if __name__ == "__main__":
    unittest.main()
