"""Step 6: evaluate the assistant on questions it was never tuned on."""
import csv
import time
from pathlib import Path

from answer import answer

EVAL_FILE = Path("eval/questions.csv")
RESULTS_FILE = Path("results/eval_results.csv")
REFUSALS = {"not_in_documents", "off_topic"}


def contains_any(text: str, options: str) -> bool:
    text = text.lower()
    return any(option.strip().lower() in text for option in options.split("|"))


def score(row: dict, result) -> dict:
    if row["category"] == "answerable":
        answered = result.status == "answered"
        return {
            "retrieval_hit": row["expected_source"] in [r.source for r in result.retrieved],
            "correct": answered and contains_any(result.text, row["must_contain"]),
            "cited_ok": answered and any(s.startswith(row["expected_source"]) for s in result.sources),
        }
    return {"retrieval_hit": "", "correct": result.status in REFUSALS, "cited_ok": ""}


def percent(part: int, whole: int) -> str:
    return f"{part}/{whole} ({part / whole:.0%})" if whole else "-"


def main():
    with EVAL_FILE.open(encoding="utf-8") as f:
        questions = list(csv.DictReader(f))

    rows = []
    for row in questions:
        start = time.perf_counter()
        result = answer(row["question"])
        seconds = time.perf_counter() - start
        rows.append({**row, "status": result.status, **score(row, result),
                     "seconds": round(seconds, 2), "answer": result.text,
                     "sources": "; ".join(result.sources)})
        print(f"{'PASS' if rows[-1]['correct'] else 'FAIL'}  [{result.status:16}] {row['question']}")

    RESULTS_FILE.parent.mkdir(exist_ok=True)
    with RESULTS_FILE.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    answerable = [r for r in rows if r["category"] == "answerable"]
    not_in_docs = [r for r in rows if r["category"] == "not_in_docs"]
    off_topic = [r for r in rows if r["category"] == "off_topic"]
    times = sorted(r["seconds"] for r in rows)

    print("\n==================== SUMMARY ====================")
    print(f"Answerable questions ({len(answerable)})")
    print(f"  Retrieval found the right document : {percent(sum(r['retrieval_hit'] for r in answerable), len(answerable))}")
    print(f"  Answer contained the right fact    : {percent(sum(r['correct'] for r in answerable), len(answerable))}")
    print(f"  Cited the right document           : {percent(sum(r['cited_ok'] for r in answerable), len(answerable))}")
    print(f"  Wrongly refused                    : {percent(sum(r['status'] in REFUSALS for r in answerable), len(answerable))}")
    print(f"Not in the documents ({len(not_in_docs)})")
    print(f"  Correctly refused                  : {percent(sum(r['correct'] for r in not_in_docs), len(not_in_docs))}")
    print(f"  Hallucinated an answer             : {percent(sum(not r['correct'] for r in not_in_docs), len(not_in_docs))}")
    print(f"Off-topic ({len(off_topic)})")
    print(f"  Refused                            : {percent(sum(r['correct'] for r in off_topic), len(off_topic))}")
    print(f"  ...blocked by the distance cut-off : {percent(sum(r['status'] == 'off_topic' for r in off_topic), len(off_topic))}")
    print(f"Overall correct                      : {percent(sum(r['correct'] for r in rows), len(rows))}")
    print(f"Time per question                    : mean {sum(times) / len(times):.2f} s, "
          f"slowest {times[-1]:.2f} s")

    failures = [r for r in rows if not r["correct"]]
    if failures:
        print("\n==================== FAILURES ====================")
        for r in failures:
            print(f"\nQ: {r['question']}  (expected: {r['category']})")
            print(f"   [{r['status']}] {r['answer']}")
    print(f"\nFull results saved to {RESULTS_FILE}")


if __name__ == "__main__":
    main()