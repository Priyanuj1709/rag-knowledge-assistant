"""Step 5: generation - answer a question from the retrieved chunks, with citations,
or say clearly that the documents don't cover it."""
import re
import sys
from dataclasses import dataclass

import ollama

from retrieve import PROBE_QUESTIONS, Result, is_relevant, retrieve

LLM_MODEL = "llama3.2:3b"
OPTIONS = {"temperature": 0, "seed": 0}

OFF_TOPIC_MESSAGE = ("Sorry, I can only help with questions about Kestrel Home orders, delivery, "
                     "returns, payments, gift cards and accounts.")
NOT_FOUND_MESSAGE = ("I'm sorry, I couldn't find the answer to that in Kestrel Home's policies. "
                     "Please contact our support team at support@kestrelhome.example.")

RULES_COMMON = (
    "You are the customer support assistant for Kestrel Home, an online shop. "
    "Answer the customer's question using ONLY the numbered passages you are given.\n"
    "Rules:\n"
    "1. Use only facts stated in the passages. Never use outside knowledge and never guess.\n"
    "2. After each fact, cite the passage it came from in square brackets, for example [1].\n"
)

PROMPTS = {
    "v1": RULES_COMMON + (
        "3. If the passages do not contain the answer, reply with only the word NOT_FOUND.\n"
        "4. Keep the answer short (1 to 3 sentences) and write in British English."
    ),
    "v2": RULES_COMMON + (
        "3. Answer only if a passage DIRECTLY answers the question. A passage that uses a similar "
        "word but describes a different situation does not answer it (for example, a passage about "
        "delivery charges does not answer a question about return charges). If no passage directly "
        "answers the question, reply with only the word NOT_FOUND.\n"
        "4. Do not mention the passages in your sentences: never write 'according to passage'. "
        "Only put the number in square brackets after the fact.\n"
        "5. Keep the answer short (1 to 3 sentences) and write in British English."
    ),
}


@dataclass
class Answer:
    question: str
    text: str
    status: str                 # "answered", "not_in_documents" or "off_topic"
    sources: list[str]
    retrieved: list[Result]

    @property
    def uncited(self) -> bool:
        return self.status == "answered" and not self.sources


def build_context(results: list[Result]) -> str:
    return "\n\n".join(f"[{number}] {result.text}" for number, result in enumerate(results, start=1))


def answer(question: str, prompt_version: str = "v2") -> Answer:
    results = retrieve(question)
    if not is_relevant(results):
        return Answer(question, OFF_TOPIC_MESSAGE, "off_topic", [], results)

    response = ollama.chat(
        model=LLM_MODEL,
        options=OPTIONS,
        messages=[
            {"role": "system", "content": PROMPTS[prompt_version]},
            {"role": "user", "content": f"Passages:\n{build_context(results)}\n\nQuestion: {question}"},
        ],
    )
    reply = response.message.content.strip()

    if "NOT_FOUND" in reply:
        return Answer(question, NOT_FOUND_MESSAGE, "not_in_documents", [], results)

    cited = []
    for number in re.findall(r"\[(\d+)\]", reply):
        number = int(number)
        if 1 <= number <= len(results) and number not in cited:
            cited.append(number)
    sources = list(dict.fromkeys(results[n - 1].citation for n in cited))
    return Answer(question, reply, "answered", sources, results)


if __name__ == "__main__":
    version = "v1" if "--v1" in sys.argv else "v2"
    print(f"Using prompt {version}")
    for group, questions in PROBE_QUESTIONS.items():
        print(f"\n==================== {group} ====================")
        for question in questions:
            result = answer(question, version)
            print(f"\nQ: {question}")
            print(f"   [{result.status}] {result.text}")
            if result.sources:
                print(f"   Sources: {'; '.join(result.sources)}")
            if result.uncited:
                print("   WARNING: answer has no valid citation")