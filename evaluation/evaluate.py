"""Measure classifier accuracy on the labelled sample tickets."""

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from triage_agent.classifier import classify
from triage_agent.models import Ticket


def main() -> None:
    samples = json.loads((PROJECT_ROOT / "data" / "sample_tickets.json").read_text(encoding="utf-8"))
    category_correct = 0
    priority_correct = 0

    for sample in samples:
        ticket = Ticket(subject=sample["subject"], message=sample["message"])
        result = classify(ticket)
        category_ok = result.category == sample["expected_category"]
        priority_ok = result.priority == sample["expected_priority"]
        category_correct += category_ok
        priority_correct += priority_ok
        mark = "PASS" if category_ok and priority_ok else "FAIL"
        print(
            f"{mark} {sample['subject']}: category={result.category} "
            f"(expected {sample['expected_category']}), priority={result.priority} "
            f"(expected {sample['expected_priority']})"
        )

    total = len(samples)
    print(f"\nCategory accuracy: {category_correct}/{total} = {category_correct / total:.1%}")
    print(f"Priority accuracy: {priority_correct}/{total} = {priority_correct / total:.1%}")


if __name__ == "__main__":
    main()
