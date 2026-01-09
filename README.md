LEXI – Language-Enhanced eXploration Interface

LEXI is a hybrid Retrieval-Augmented Generation (RAG) assistant that combines static knowledge bases with real-time user uploads. It is powered by Groq’s ultra-low-latency LLaMA-3, FAISS vector search, and an interactive Streamlit UI to deliver fast, context-aware, and source-grounded responses.

🚀 Overview

LEXI is an end-to-end RAG-based conversational assistant designed to retrieve, reason over, and generate accurate answers from:

Static knowledge (preloaded documents)

Dynamic knowledge (user-uploaded files at runtime)

It leverages semantic vector retrieval for high-relevance context selection and a low-latency LLM for response generation, ensuring both speed and accuracy with transparent source attribution.

✨ Key Features

🔍 Hybrid RAG Pipeline
Combines pre-indexed static data with dynamically uploaded user documents.

⚡ Groq-Powered Inference
Ultra-fast response generation using Groq-hosted LLaMA-3.

🧩 FAISS Vector Retrieval
Efficient similarity search over high-dimensional embeddings.

🧠 HuggingFace Embeddings
Semantic vectorization using sentence-transformer models.

📚 Multi-Retriever Orchestration
Parallel querying and merging of multiple FAISS indexes via a combined retriever.

💬 Streamlit UI
Interactive chat interface with persistent session state and source references.

🛠 Tech Stack

Language: Python

LLM: LLaMA-3 (via Groq API)

Framework: LangChain

Vector Store: FAISS

Embeddings: HuggingFace Sentence Transformers

UI: Streamlit

⚙️ Architecture & End-to-End Flow
1. Startup

On application startup:

Loads LLaMA-3 via Groq API

Initializes HuggingFace embeddings

Loads a FAISS vector store built from pre-indexed documents in /data

Initializes Streamlit session state:

Chat history

Uploaded documents

Active retrievers

2. Data Ingestion
Static Knowledge

All documents inside /data are:

Chunked

Embedded

Indexed into a FAISS vector store at startup

Dynamic User Uploads

Supports PDF / TXT / MD files

Uploaded files are:

Parsed

Chunked using RecursiveCharacterTextSplitter

Embedded using HuggingFace embeddings

Indexed into a new FAISS retriever at runtime

3. Retrieval Layer

LEXI maintains multiple retrievers:

Static retriever (preloaded data)

Dynamic retrievers (user-uploaded files)

A CombinedRetrieverRunnable queries all retrievers in parallel and merges results to maximize recall and contextual coverage.

4. Query Flow

User submits a query via the chat interface

Recent conversation turns are appended for context

The RAG pipeline executes:

Retrieve relevant document chunks

Inject context into a structured prompt template

Generate an answer using Groq-hosted LLaMA-3

Parse and format the response

5. Response

The generated answer is displayed in the Streamlit UI

Source documents used for retrieval are shown for transparency

Session state persists across interactions

📌 Project Type

Hybrid Static + Dynamic RAG Assistant
(Static knowledge base + real-time document ingestion)

🔮 Future Enhancements

Vector database integration (Pinecone / Weaviate) for large-scale deployments

RAG re-ranking for improved retrieval precision

Multi-modal support (images + text)

Cloud deployment on AWS / GCP / Azur
