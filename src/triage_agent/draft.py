"""Draft reply generation grounded in retrieved knowledge-base text."""

from .knowledge_base import Article
from .models import Classification, Ticket


def _first_guidance(article: Article) -> str:
    lines = [line.strip("- ").strip() for line in article.text.splitlines() if line.strip()]
    guidance = [line for line in lines if not line.startswith("#")]
    return " ".join(guidance[:2])


def create_draft(ticket: Ticket, classification: Classification, articles: list[Article]) -> str:
    if articles:
        guidance = _first_guidance(articles[0])
        body = (
            f"Thanks for contacting us about \"{ticket.subject}\". "
            f"Based on our guidance: {guidance} "
            "Please try this and reply if the issue continues, and we will investigate further."
        )
    else:
        body = (
            f"Thanks for contacting us about \"{ticket.subject}\". "
            "We have received your request and a support specialist will review it. "
            "We will update you once we have checked the details."
        )

    return f"Hello,\n\n{body}\n\nRegards,\nSupport Team"
