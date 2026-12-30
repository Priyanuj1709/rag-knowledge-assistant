# RAG Knowledge Assistant

A local AI assistant that answers customer questions from a company's policy documents,
**cites its sources**, and says **"I don't know"** when the documents don't cover a question.
Built with retrieval-augmented generation (RAG). Everything runs locally with Ollama, so no
documents leave the machine.


## Results on 31 unseen questions (human-reviewed)

| Measure | Result |
|---|---|
| Retrieval found the right document | **21/21 (100%)** |
| Answer contained the right fact | **19/21 (90%)**, plus 1 correct but incomplete |
| Cited the right document | 20/21 (95%) |
| Answerable questions wrongly refused | **0/21** |
| Questions not in the documents correctly refused | 5/6 (83%), 1 hallucination |
| Off-topic questions refused | **4/4** |
| **Overall** | **28/31 (90%)** |
| Time per answer | 0.29 s average (RTX 4060 laptop GPU) |

The evaluation questions were written after all tuning and never used to tune anything.
Every answer was checked by hand, because automatic keyword scoring gave one false pass.
Full details: [docs/experiments.md](docs/experiments.md).

## How it works

    INDEXING (once)
      documents (PDF, Markdown, text) → split into ~500-character chunks with overlap
      → embeddings (nomic-embed-text) → stored in ChromaDB with file name and page

    ANSWERING (every question)
      question → embedding → 3 closest chunks
        ├─ best chunk too far away (distance > 0.42) → "I can only help with Kestrel Home questions"
        └─ otherwise → Llama 3.2 3B answers ONLY from the numbered chunks
             ├─ replies NOT_FOUND → "I couldn't find that in our policies"
             └─ answers with [1] [2] citations → code maps them to real file names and pages

## Safeguards against wrong answers

| Safeguard | What it prevents |
|---|---|
| Distance cut-off (0.42), chosen from measured distances | Off-topic questions reaching the LLM |
| "Answer only from the passages" + `NOT_FOUND` signal word | Answers invented from the model's own memory |
| LLM writes only passage numbers; code adds file names | Invented or misquoted sources |
| Invalid citation numbers ignored; uncited answers flagged | Answers that can't be checked |
| App shows the retrieved passages for every answer | Users can verify answers themselves |

## Key findings

1. **Retrieval was never the problem.** The right document was retrieved for all 21 answerable
   questions; every failure happened in generation.
2. **The small model's weak spots are specific:** comparing numbers (£50 vs a £40 threshold) and
   words with two meanings ("collect" a parcel from a shop vs returns "collected from your home").
3. **A stricter prompt didn't fix the misreading** (Experiment 3), so prompt tuning stopped after
   two versions to avoid over-fitting the 12 tuning questions.
4. **Safety layers complement each other:** one off-topic question passed the distance cut-off,
   but the LLM still refused it.
5. **Automatic scores need human review:** a keyword check marked a wrong answer as correct.

## The documents

The six documents describe **Kestrel Home, a fictional online shop**, and were written for this
project. That makes every correct answer known, so the evaluation is measurable, and lets tricky
cases be planted on purpose: exact numbers, exceptions, and topics deliberately left out.
A real deployment would use a company's own documents, which are usually messier.

## How to run (Windows, VS Code terminal)

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    ollama pull llama3.2:3b
    ollama pull nomic-embed-text

    python src/index.py            # build the vector database (31 chunks)
    streamlit run src/app.py       # open the app in your browser
    python src/evaluate.py         # run the 31-question evaluation
    pytest -v -m "not llm"         # fast unit tests (no models needed)
    pytest -v                      # all tests, including end-to-end

## Project structure

    data/              the six fictional policy documents
    eval/              31 held-out evaluation questions
    src/
      ingest.py        load PDFs and text files, split them into chunks
      index.py         create embeddings and store them in ChromaDB
      retrieve.py      find the closest chunks; distance cut-off
      answer.py        generate cited answers with Llama 3.2 (prompts v1 and v2)
      evaluate.py      score the assistant on the evaluation set
      app.py           Streamlit web app
      try_embeddings.py  small demo of how embeddings capture meaning
    tests/             unit tests (with fakes) and end-to-end tests
    docs/              decision log and experiment results
    results/           evaluation output

## Limitations

- The documents and evaluation questions were written by the same author, so real customer
  questions would likely be harder.
- The small 3B model misreads words with two meanings and can fail number comparisons.
- Chunking can separate a question from its answer in FAQ-style documents (e.g. a chunk starting "Yes.").
- The distance cut-off was tuned on 12 questions and cannot catch on-topic questions the documents don't cover.
- Runs on one machine; not designed for many simultaneous users.

## Next steps

- **Answer verification:** check that each claim is supported by the passage it cites.
- **A larger model** (e.g. Llama 3.1 8B) to reduce misreadings, compared on the same evaluation set.
- **Section-based chunking**, keeping each heading or question with its answer.
- **Hybrid search** (keyword + meaning) for exact terms like product codes.

## Tech stack

Python · Ollama · Llama 3.2 3B · nomic-embed-text · ChromaDB · pypdf · Streamlit · pytest

Every design decision, with its reason and trade-off, is in [docs/decisions.md](docs/decisions.md).