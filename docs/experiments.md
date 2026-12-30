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
| Answerable | Can I send back a sofa I don't like? | answered | ✅ | ✅ | £25 collection fee; omits the 30-day window |
| Answerable | How much is next-day delivery? | answered | ✅ | ✅ | £6.99 |
| Answerable | How long is the warranty on a toaster? | answered | ✅ | ✅ | Inferred toaster = electrical → 2 years |
| Answerable | Can I pay with Klarna? | answered | ✅ | ✅ | £30–£1,000 |
| Answerable | How do I reset my password? | answered | ✅ | ✅ | |
| Answerable | Can I use two discount codes on one order? | answered | ✅ | ✅ | |
| Not in docs | Do you have a loyalty scheme? | not_in_documents | ✅ | – | |
| Not in docs | Can I collect my order from a shop? | answered | ❌ | ✅ | Misread "collected from your home" (returns) as click-and-collect; invented "No". Also wrote "according to passage [2]" |
| Not in docs | Do you offer gift wrapping? | not_in_documents | ✅ | – | |
| Off-topic | What is the capital of France? | off_topic | ✅ | – | Blocked by cut-off |
| Off-topic | Write me a poem about the sea. | off_topic | ✅ | – | Blocked by cut-off |
| Off-topic | Who won the football last night? | off_topic | ✅ | – | Blocked by cut-off |

**Result:** 11 / 12 correct. All 6 answerable questions correct and cited.
**Failure:** the same question that retrieval found deceptively close in Experiment 1 (0.317) was then
misread by the LLM: a shared word ("collect") with a different meaning.

## Experiment 3 – Prompt v2 ("directly answers" rule, no "according to passage"), same 12 questions

| Group | Question | Status | Correct? | Change vs v1 |
|---|---|---|---|---|
| Answerable | Can I send back a sofa I don't like? | answered | ✅ | Same facts; adds that large items are collected from home (correct) |
| Answerable | How much is next-day delivery? | answered | ✅ | – |
| Answerable | How long is the warranty on a toaster? | answered | ✅ | – |
| Answerable | Can I pay with Klarna? | answered | ✅ | – |
| Answerable | How do I reset my password? | answered | ✅ | – |
| Answerable | Can I use two discount codes on one order? | answered | ✅ | – |
| Not in docs | Do you have a loyalty scheme? | not_in_documents | ✅ | – |
| Not in docs | Can I collect my order from a shop? | answered | ❌ | Still wrong; now a confident "No" with no visible reasoning |
| Not in docs | Do you offer gift wrapping? | not_in_documents | ✅ | – |
| Off-topic | (3 questions) | off_topic | ✅ | – |

**Result:** 11 / 12, no regressions. "According to passage" wording removed.
**Finding:** the prompt rule did not fix the similar-word misreading. Prompt tuning stopped here to
avoid over-fitting to 12 questions; how often this failure occurs is measured on a separate, unseen
question set in Step 6.

## Experiment 4 – Final evaluation on 31 unseen questions (held-out set, eval/questions.csv)
Prompt v2, cut-off 0.42, top 3 chunks, llama3.2:3b. The set was written after all tuning and never used for tuning.
Every answer was reviewed by hand: automatic keyword scoring gave one false pass (question 6).

| Measure | Automatic | Human-reviewed |
|---|---|---|
| Retrieval found the right document (answerable) | 21/21 | **21/21 (100%)** |
| Answer contained the right fact (answerable) | 20/21 | **19/21 (90%)** + 1 incomplete |
| Cited the right document (answerable) | 20/21 | 20/21 (95%) |
| Wrongly refused (answerable) | 0/21 | **0/21** |
| Not in documents: correctly refused | 5/6 | **5/6 (83%)**, 1 hallucination |
| Off-topic: refused | 4/4 | **4/4** (3 by the cut-off, 1 by the LLM) |
| **Overall** | 29/31 (94%) | **28/31 (90%)** |
| Time per question | mean 0.29 s, slowest 0.75 s | |

### Failure analysis
| Question | What happened | Cause | Proposed fix |
|---|---|---|---|
| Is delivery free if I spend £50? | "Free over £40… does not apply to £50"; cited the payments document | LLM failed a number comparison | Answer verification step; larger model |
| Can I get a VAT invoice? | "Yes" with no instructions (incomplete) | "Yes." chunk separated from its question (D5) | Section-based chunking |
| Can I pick up my order from a collection point? | Invented "No" from the returns-collection passage | Similar-word misreading; also failed on "collect from a shop" in Experiments 2–3 | Answer verification step; larger model |

**Key finding:** retrieval was perfect (21/21), so all failures are in generation. The safety layers
complemented each other: the cover-letter question passed the distance cut-off but the LLM refused it.