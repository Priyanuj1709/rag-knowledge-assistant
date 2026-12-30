"""Step 4: retrieval - find the chunks most relevant to a question,
and decide whether they are relevant enough to answer from."""
from dataclasses import dataclass

from index import embed_query, get_collection

TOP_K = 3
MAX_DISTANCE = 0.42   # placeholder: we will set this from the measurements in Step 4b


@dataclass
class Result:
    text: str
    source: str
    page: int
    distance: float

    @property
    def citation(self) -> str:
        return f"{self.source}, page {self.page}" if self.page else self.source


def retrieve(question: str, k: int = TOP_K) -> list[Result]:
    found = get_collection().query(query_embeddings=[embed_query(question)], n_results=k)
    return [Result(text, meta["source"], meta["page"], distance)
            for text, meta, distance in zip(found["documents"][0],
                                            found["metadatas"][0],
                                            found["distances"][0])]


def is_relevant(results: list[Result], max_distance: float = MAX_DISTANCE) -> bool:
    return bool(results) and results[0].distance <= max_distance


PROBE_QUESTIONS = {
    "answered in the documents": [
        "Can I send back a sofa I don't like?",
        "How much is next-day delivery?",
        "How long is the warranty on a toaster?",
        "Can I pay with Klarna?",
        "How do I reset my password?",
        "Can I use two discount codes on one order?",
    ],
    "on-topic but NOT in the documents": [
        "Do you have a loyalty scheme?",
        "Can I collect my order from a shop?",
        "Do you offer gift wrapping?",
    ],
    "completely off-topic": [
        "What is the capital of France?",
        "Write me a poem about the sea.",
        "Who won the football last night?",
    ],
}


if __name__ == "__main__":
    best = {}
    for group, questions in PROBE_QUESTIONS.items():
        print(f"\n=== {group} ===")
        best[group] = []
        for question in questions:
                results = retrieve(question)
                top = results[0]
                best[group].append(top.distance)
                decision = "answer" if is_relevant(results) else "REFUSE"
                print(f"  {top.distance:.3f}  {decision:6}  {question:45}  -> {top.citation}")

    related = max(best["answered in the documents"])
    off_topic = min(best["completely off-topic"])
    print(f"\nWorst (largest) distance among answerable questions: {related:.3f}")
    print(f"Best (smallest) distance among off-topic questions: {off_topic:.3f}")
    if related < off_topic:
        print(f"Clear gap. A cut-off in the middle would be about {(related + off_topic) / 2:.2f}")
    else:
        print("The groups overlap: no single cut-off separates them cleanly.")