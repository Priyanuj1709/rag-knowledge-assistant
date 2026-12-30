# Decision log

| # | Decision | Why | Trade-off / risk |
|---|---|---|---|
| D1 | Everything runs locally with Ollama (Llama 3.2 3B for answers) | Documents never leave the machine | A small model may follow "answer only from the documents" less reliably; we will measure it |
| D2 | nomic-embed-text as the embedding model | Small, fast, built for search; runs in Ollama | Quality below the largest embedding models |
| D3 | ChromaDB as the vector database | Simple, runs locally, no server to manage | Not designed for millions of documents (not needed here) |
| D4 | Fictional e-commerce policy documents (PDF + text) | Exact correct answers are known, so evaluation is measurable; tricky cases can be planted; safe to publish | Cleaner than real company documents |