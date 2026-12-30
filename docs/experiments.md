# Experiments

## Experiment 1 – Retrieval distances on 12 probe questions (tuning set)
Embedding model: nomic-embed-text, cosine distance, top-1 result shown.

| Group | Question | Best distance | Top source | Right document? |
|---|---|---|---|---|
| Answerable | Can I send back a sofa I don't like? | | | |
| Answerable | How much is next-day delivery? | | | |
| Answerable | How long is the warranty on a toaster? | | | |
| Answerable | Can I pay with Klarna? | | | |
| Answerable | How do I reset my password? | | | |
| Answerable | Can I use two discount codes on one order? | | | |
| Not in docs | Do you have a loyalty scheme? | | | – |
| Not in docs | Can I collect my order from a shop? | | | – |
| Not in docs | Do you offer gift wrapping? | | | – |
| Off-topic | What is the capital of France? | | | – |
| Off-topic | Write me a poem about the sea. | | | – |
| Off-topic | Who won the football last night? | | | – |

**Worst answerable distance:** _ · **Best off-topic distance:** _ · **Gap?** _
**Observations:** _