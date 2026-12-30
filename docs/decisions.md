# Decision log

| # | Decision | Why | Trade-off / risk |
|---|---|---|---|
| D1 | Everything runs locally with Ollama (Llama 3.2 3B for answers) | Documents never leave the machine | A small model may follow "answer only from the documents" less reliably; we will measure it |
| D2 | nomic-embed-text as the embedding model | Small, fast, built for search; runs in Ollama | Quality below the largest embedding models |
| D3 | ChromaDB as the vector database | Simple, runs locally, no server to manage | Not designed for millions of documents (not needed here) |
| D4 | Fictional e-commerce policy documents (PDF + text) | Exact correct answers are known, so evaluation is measurable; tricky cases can be planted; safe to publish | Cleaner than real company documents |
| D5 | Chunks of up to 500 characters built from whole sentences, with a 1-sentence overlap | Precise embeddings and citations; no sentence cut in half; facts on a boundary aren't lost | Q&A documents can separate a question from its answer ("Yes." starts a chunk); to be measured in Step 6 |
| D6 | PDFs read page by page; every chunk stores its file name and page | Answers can cite exactly where they came from | 
| D7 | Six fictional Kestrel Home documents (3 PDF, 2 Markdown, 1 text) with deliberate gaps | Tests loading of mixed formats; gaps test "I don't know" answers 
| D8 | We compute embeddings ourselves with nomic-embed-text (embedding_function=None) | Chunks and questions must be embedded by the same model; keeps everything local 
| D9 | "search_document:" / "search_query:" prefixes | nomic-embed-text is trained with them; improves matching questions to answers 
| D10 | Cosine distance in ChromaDB | Same similarity measure as the Step 1 demo; standard for text embeddings 
| D11 | The index is rebuilt from scratch on every run (clear, then add) | No duplicates or stale chunks after documents change | Re-embeds everything each time; fine for 31 chunks, slow for very large document sets |
| D12 | chroma_db/ not committed to Git | It is rebuilt from the documents with one command 
| D13 | Retrieve the top 3 chunks per question | Enough to cover answers spread over 2 chunks without flooding the LLM with irrelevant text | Answers needing 4+ chunks would be incomplete |
| D14 | Relevance cut-off MAX_DISTANCE = 0.42 (Experiment 1) | Above all answerable questions (max 0.327), below all off-topic ones (min 0.462); biased towards answering because a wrongly blocked question has no backup | Tuned on 12 questions; cannot catch on-topic questions the documents don't cover |
| D15 | Off-topic questions (beyond the cut-off) get a fixed reply without calling the LLM | Faster, and impossible to answer wrongly |
| D16 | The LLM signals "not in the documents" with the single word NOT_FOUND; code shows a fixed friendly message | Easy for code to detect and test; consistent wording for customers | The model may answer instead of using the signal word; measured in Experiments 2 and Step 6 |
| D17 | The LLM cites passage numbers only; code maps them to file names and pages, and ignores invalid numbers | The model cannot invent a source | A cited passage may still not support the claim; checked in Step 6 |
| D18 | Answers without any valid citation are flagged ("uncited") | An uncited answer cannot be checked against the documents |
| D19 | Prompt v2: answer only if a passage DIRECTLY answers; a similar word in a different situation is not an answer | Experiment 2: "collect from a shop" was answered from a passage about collecting returns from a home | Stricter rules may cause wrong refusals; checked for regressions on all 12 questions |
| D20 | The fix uses a general rule with an example from a different topic, not the failing question itself | Writing the test question into the prompt would only memorise the answer and inflate the results |
| D21 | Ban "according to passage" wording | Customers don't know what a "passage" is |
| D22 | Keep prompt v2; stop prompt tuning after 2 versions | v2 removed "according to passage" with no regressions; further tuning on 12 questions risks over-fitting | Click-and-collect misreading remains a known failure; its frequency is measured in Step 6 |
| D23 | Held-out evaluation set of 31 questions in eval/ (not data/), written after tuning | An honest estimate needs questions that played no part in any decision; files in data/ would be indexed | Written by the same author as the documents, so likely easier than real customers' questions |
| D24 | Automatic keyword scoring plus a manual review of every answer; human-reviewed figures are the headline | Keyword scoring gave a false pass (question 6) | Manual review doesn't scale to large sets |
| D25 | No changes after the final evaluation; failures documented with proposed fixes | Tuning on the test set would invalidate the results | Known failures remain in this version |
| D26 | Streamlit for the user interface | A working web app in pure Python; standard for AI demos | Runs on one machine; not built for many simultaneous users |
| D27 | The app shows the retrieved passages and distances for every answer | Users can check answers themselves; makes failures easy to diagnose | Shows more detail than a real customer would need |
| D28 | Uploaded files keep only their file name and are saved in data/, then the index is rebuilt | Prevents writing outside the data folder; keeps the index in sync with the documents | Rebuilding re-embeds every document (fine at this size) |