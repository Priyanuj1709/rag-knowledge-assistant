# RAG Knowledge Assistant 🚧 (work in progress)

A local AI assistant that answers questions about your own documents, with sources cited.

It uses **retrieval-augmented generation (RAG)**: instead of relying on what the AI model memorised during training, it first searches your documents for the most relevant passages, then asks the model to answer using only those passages. This keeps answers grounded in your content and makes them checkable.

Everything runs locally with Ollama, so no documents leave your machine.

## Planned features
- [ ] Load PDF and text documents and split them into searchable chunks
- [ ] Create embeddings and store them in a ChromaDB vector database
- [ ] Retrieve relevant chunks and generate answers with a local Llama model
- [ ] Cite the source document for every answer
- [ ] Simple Streamlit interface to upload documents and ask questions
- [ ] Evaluate answer quality on a set of test questions

## Tech stack
Python · Ollama (Llama 3.2) · nomic-embed-text · ChromaDB · Streamlit

## Status
Project setup complete. Build in progress.