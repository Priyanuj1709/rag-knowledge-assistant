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