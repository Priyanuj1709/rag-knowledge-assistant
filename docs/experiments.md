# Experiments

## Experiment 1 – Retrieval distances on 12 probe questions (tuning set)
Embedding model: nomic-embed-text, cosine distance, top-1 result shown.

| Group | Question | Best distance | Top source | Right document? |
|---|---|---|---|---|
| Answerable | Can I send back a sofa I don't like? | 0.327 | returns_and_refunds.pdf, p1 | ✅ |
| Answerable | How much is next-day delivery? | 0.233 | delivery_policy.pdf, p1 | ✅ |
| Answerable | How long is the warranty on a toaster? | 0.249 | warranty_and_faulty_items.pdf, p1 | ✅ |
| Answerable | Can I pay with Klarna? | 0.240 | payments_and_billing.md | ✅ |
| Answerable | How do I reset my password? | 0.283 | account_and_privacy_faq.md | ✅ |
| Answerable | Can I use two discount codes on one order? | 0.286 | promotions_and_gift_cards.txt | ✅ |
| Not in docs | Do you have a loyalty scheme? | 0.396 | promotions_and_gift_cards.txt | – |
| Not in docs | Can I collect my order from a shop? | 0.317 | returns_and_refunds.pdf, p1 | – |
| Not in docs | Do you offer gift wrapping? | 0.378 | promotions_and_gift_cards.txt | – |
| Off-topic | What is the capital of France? | 0.483 | delivery_policy.pdf, p1 | – |
| Off-topic | Write me a poem about the sea. | 0.462 | payments_and_billing.md | – |
| Off-topic | Who won the football last night? | 0.548 | delivery_policy.pdf, p1 | – |

**Worst answerable distance:** 0.327 · **Best off-topic distance:** 0.462 · **Gap?** Yes (0.135)

**Observations:**
- Retrieval found the right document for all 6 answerable questions, despite different wording.
- Off-topic questions are clearly further away, so a distance cut-off can catch them.
- Questions that are on-topic but not covered (0.317–0.396) overlap with answerable ones and cannot be
  separated by distance. "Can I collect my order from a shop?" (0.317) was closer than a genuine question,
  because it matched the chunk about large items being *collected from your home*.
- **Decision:** cut-off set to 0.42 rather than the midpoint 0.39. Blocking a real question has no backup,
  while an off-topic question let through is still handled by the answer step's "only answer from the
  passages" rule. Based on 12 questions only; re-checked on new questions in Step 6.


  ## Experiment 2 – Answers with citations (prompt v1), on the 12 probe questions
Model: llama3.2:3b, temperature 0, top 3 chunks, cut-off 0.42.

| Group | Question | Status | Answer correct? | Cited? | Notes |
|---|---|---|---|---|---|
| Answerable | Can I send back a sofa I don't like? | | | | |
| Answerable | How much is next-day delivery? | | | | |
| Answerable | How long is the warranty on a toaster? | | | | |
| Answerable | Can I pay with Klarna? | | | | |
| Answerable | How do I reset my password? | | | | |
| Answerable | Can I use two discount codes on one order? | | | | |
| Not in docs | Do you have a loyalty scheme? | | | – | |
| Not in docs | Can I collect my order from a shop? | | | – | |
| Not in docs | Do you offer gift wrapping? | | | – | |
| Off-topic | What is the capital of France? | | | – | |
| Off-topic | Write me a poem about the sea. | | | – | |
| Off-topic | Who won the football last night? | | | – | |

**Result:** _ / 12 correct.