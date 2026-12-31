"""Command-line demo for the triage workflow."""

import argparse
from pathlib import Path

from .models import Ticket
from .service import TriageService

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    parser = argparse.ArgumentParser(description="Triage a support ticket.")
    parser.add_argument("--subject", default="Charged twice for my subscription")
    parser.add_argument(
        "--message",
        default="I was charged twice this month and need a refund for the duplicate payment.",
    )
    parser.add_argument("--email", default="customer@example.com")
    parser.add_argument(
        "--decision",
        choices=["approve", "edit", "reject"],
        help="Optional human decision. Without it, the ticket waits for approval.",
    )
    args = parser.parse_args()

    service = TriageService(
        knowledge_base_folder=PROJECT_ROOT / "knowledge_base",
        audit_path=PROJECT_ROOT / "data" / "audit_log.jsonl",
    )
    ticket = Ticket(subject=args.subject, message=args.message, customer_email=args.email)
    result = service.triage(ticket)

    print(f"Ticket: {result.ticket.id}")
    print(f"Category: {result.classification.category}")
    print(f"Priority: {result.classification.priority}")
    print(f"Confidence: {result.classification.confidence:.2f}")
    print(f"Reason: {result.classification.reason}")
    print(f"Knowledge sources: {', '.join(result.knowledge_sources) or 'None'}")
    print(f"Status: {result.status}")
    print("\nDraft reply:\n")
    print(result.draft_reply)

    if args.decision:
        edited = result.draft_reply + "\n\nP.S. We have prioritised your case." if args.decision == "edit" else None
        result = service.decide(result, args.decision, edited_reply=edited)
        print(f"\nHuman decision: {args.decision}")
        print(f"Final status: {result.status}")


if __name__ == "__main__":
    main()
