import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from triage_agent.classifier import classify
from triage_agent.models import Ticket
from triage_agent.service import TriageService


class ClassifierTests(unittest.TestCase):
    def test_billing_ticket(self) -> None:
        ticket = Ticket("Charged twice", "I need a refund for a duplicate payment.")
        result = classify(ticket)
        self.assertEqual(result.category, "billing")
        self.assertEqual(result.priority, "high")

    def test_urgent_technical_ticket(self) -> None:
        ticket = Ticket("Production down", "Urgent: every request returns a 500 error.")
        result = classify(ticket)
        self.assertEqual(result.category, "technical_issue")
        self.assertEqual(result.priority, "urgent")

    def test_unknown_ticket_goes_to_general(self) -> None:
        ticket = Ticket("Hello", "Something feels different today.")
        result = classify(ticket)
        self.assertEqual(result.category, "general_question")
        self.assertLess(result.confidence, 0.5)


class WorkflowTests(unittest.TestCase):
    def test_human_approval_and_audit_log(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            audit_path = Path(folder) / "audit.jsonl"
            service = TriageService(PROJECT_ROOT / "knowledge_base", audit_path)
            ticket = Ticket("Cannot login", "My password is not accepted at login.")

            result = service.triage(ticket)
            self.assertEqual(result.status, "awaiting_approval")
            self.assertIn("Account Access and Password Reset", result.knowledge_sources)
            self.assertIn("password reset", result.draft_reply.lower())

            approved = service.decide(result, "approve")
            self.assertEqual(approved.status, "approved")
            self.assertEqual(len(audit_path.read_text(encoding="utf-8").splitlines()), 2)

    def test_reject_decision(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            service = TriageService(PROJECT_ROOT / "knowledge_base", Path(folder) / "audit.jsonl")
            result = service.triage(Ticket("Invoice", "Please explain this invoice payment."))
            rejected = service.decide(result, "reject")
            self.assertEqual(rejected.status, "rejected")


if __name__ == "__main__":
    unittest.main()
