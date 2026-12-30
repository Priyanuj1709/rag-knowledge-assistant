"""Step 1: see what an embedding is, and why it lets us search by MEANING."""
import math

import ollama

MODEL = "nomic-embed-text"


def embed(text: str) -> list[float]:
    """Turn a piece of text into a list of numbers (its embedding)."""
    return ollama.embed(model=MODEL, input=text)["embeddings"][0]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """How similar two embeddings are: 1.0 = same direction (same meaning), lower = less related."""
    dot = sum(x * y for x, y in zip(a, b))
    size_a = math.sqrt(sum(x * x for x in a))
    size_b = math.sqrt(sum(y * y for y in b))
    return dot / (size_a * size_b)


sentences = [
    "How do I send back a jacket that doesn't fit?",
    "What is your returns policy for clothing?",
    "My parcel still hasn't arrived.",
    "When will my delivery turn up?",
]

vectors = [embed(s) for s in sentences]
print(f"Each sentence becomes a list of {len(vectors[0])} numbers.")
print("The first 5 numbers of sentence 1:", [round(x, 3) for x in vectors[0][:5]], "\n")

print("Similarity between each pair (higher = closer in meaning):")
for i in range(len(sentences)):
    for j in range(i + 1, len(sentences)):
        score = cosine_similarity(vectors[i], vectors[j])
        print(f"  {score:.2f}   '{sentences[i]}'  vs  '{sentences[j]}'")