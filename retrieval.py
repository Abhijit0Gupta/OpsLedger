
import re
from pathlib import Path
from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass(frozen=True)
class PolicyChunk:
    document: str
    section: str
    effective_date: str
    content: str

    @property
    def citation(self) -> str:
        return f"[{self.document}, {self.section}]"


class PolicyRetriever:

    def __init__(self, policy_dir=None):
        self.policy_dir = Path(
            policy_dir or Path(__file__).parent / "policies"
        )

        self.chunks = self._load_policies()

        if not self.chunks:
            raise ValueError("No policy documents found.")

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True
        )

        self.matrix = self.vectorizer.fit_transform([
            f"{chunk.document} {chunk.section} {chunk.content}"
            for chunk in self.chunks
        ])

    def _load_policies(self):
        chunks = []

        for path in sorted(self.policy_dir.glob("*.md")):
            text = path.read_text(encoding="utf-8-sig").strip()

            document = text.splitlines()[0].lstrip("# ").strip()

            date_match = re.search(
                r"Effective:\s*(\d{4}-\d{2}-\d{2})", text
            )

            effective_date = (
                date_match.group(1) if date_match else "Unknown"
            )

            sections = re.split(r"(?m)^##\s+", text)

            for section in sections[1:]:
                heading, _, content = section.partition("\n")

                chunks.append(
                    PolicyChunk(
                        document=document,
                        section=heading.strip(),
                        effective_date=effective_date,
                        content=content.strip()
                    )
                )

        return chunks

    def search(
        self,
        query: str,
        top_k: int = 6,
        min_score: float = 0.08
    ):
        if not query.strip():
            return []

        query_vector = self.vectorizer.transform([query])

        scores = cosine_similarity(
            query_vector, self.matrix
        ).flatten()

        ranked = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True
        )

        results = []

        for i in ranked:
            if scores[i] < min_score:
                continue

            chunk = self.chunks[i]

            results.append({
                "document": chunk.document,
                "section": chunk.section,
                "effective_date": chunk.effective_date,
                "content": chunk.content,
                "citation": chunk.citation,
                "score": round(float(scores[i]), 4)
            })

            if len(results) >= top_k:
                break

        return results

    def build_context(self, query: str):
        results = self.search(query)

        if not results:
            return "", []

        context = "\n\n".join(
            f"{item['citation']}\n"
            f"Effective: {item['effective_date']}\n"
            f"{item['content']}"
            for item in results
        )

        return context, results


if __name__ == "__main__":
    retriever = PolicyRetriever()

    print(f"Loaded {len(retriever.chunks)} policy sections.")

    queries = [
        "Enterprise customer restocking fee after 20 days",
        "Refund window for European Union customers",
        "Refund for a defective product",
        "What is the capital of Mars?"
    ]

    for query in queries:
        print(f"\nQUERY: {query}")
        print("-" * 60)

        results = retriever.search(query, top_k=3)

        if not results:
            print("No relevant policy found. Escalation required.")

        for result in results:
            print(result["citation"])
            print("Score:", result["score"])
            print(result["content"])
            print()
