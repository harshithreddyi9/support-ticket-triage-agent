"""Tiny keyword search over local knowledge-base articles.

v0.1 uses transparent keyword scoring. Later versions can replace this
with embeddings and vector search behind the same search() function.
"""

from dataclasses import dataclass
from pathlib import Path


@dataclass
class Article:
    title: str
    path: Path
    text: str


class KnowledgeBase:
    def __init__(self, folder: Path) -> None:
        self.articles: list[Article] = []
        for path in sorted(folder.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            title = text.splitlines()[0].lstrip("# ").strip() if text else path.stem
            self.articles.append(Article(title=title, path=path, text=text))

    def search(self, query: str, limit: int = 2) -> list[Article]:
        words = {word.strip(".,!?").lower() for word in query.split() if len(word) > 3}
        scored: list[tuple[int, Article]] = []

        for article in self.articles:
            haystack = article.text.lower()
            score = sum(1 for word in words if word in haystack)
            if score:
                scored.append((score, article))

        scored.sort(key=lambda item: item[0], reverse=True)
        return [article for _, article in scored[:limit]]
