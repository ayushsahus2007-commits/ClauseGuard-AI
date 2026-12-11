# ClauseGuard AI

A Retrieval-Augmented Generation (RAG) based contract review assistant that answers questions about contract documents using locally hosted language models.

ClauseGuard AI focuses on:

- Contract document ingestion (PDF and TXT)
- Semantic search using vector embeddings
- Permission-based document access
- Three-way answer classification: `ANSWER`, `PARTIAL`, and `NOT_FOUND`
- Retrieval and answer evaluation
- Source-grounded responses to reduce hallucinations

## Tech Stack

- **Language:** Python
- **LLM:** Llama 3.1 (8B) via Ollama
- **Embedding Model:** nomic-embed-text
- **Vector Database:** ChromaDB
- **PDF Processing:** PyMuPDF
- **HTTP Client:** Requests
- **Version Control:** Git and GitHub

All models currently run locally through Ollama.

## Architecture

The system follows a Retrieval-Augmented Generation (RAG) pipeline:

1. **Document Ingestion:** Read contract documents in PDF or TXT format.
2. **Text Chunking:** Split extracted text into smaller overlapping chunks.
3. **Embedding Generation:** Generate vector embeddings using `nomic-embed-text`.
4. **Vector Storage:** Store document chunks and metadata in ChromaDB.
5. **Retrieval:** Retrieve relevant chunks using semantic similarity search.
6. **Permission Filtering:** Restrict document retrieval based on user roles.
7. **Answer Generation:** Use Llama 3.1 to generate context-grounded answers.
8. **Classification:** Classify responses as `ANSWER`, `PARTIAL`, or `NOT_FOUND`.

### Pipeline Overview

```text
Contract PDF / TXT
       |
       v
Text Extraction
       |
       v
Text Chunking
       |
       v
Embedding Generation
       |
       v
     ChromaDB
       |
       v
Permission-Aware Retrieval
       |
       v
    Llama 3.1
       |
       v
ANSWER / PARTIAL / NOT_FOUND
```
## Evaluation Results

The RAG pipeline was evaluated using 10 test questions across three answer categories:

- `ANSWER`: Questions with information available in the contract.
- `PARTIAL`: Questions where some information is available, but the requested detail is missing.
- `NOT_FOUND`: Questions whose answers are not available in the contract.

### Chunking Strategy Comparison

| Metric | 30 words | 50 words | 100 words |
|---|---:|---:|---:|
| Retrieval Hit Rate | 100% | 100% | 100% |
| Factual Accuracy | 80% | 100% | 100% |
| Category Accuracy | 100% | 90% | 100% |

**Experimental settings:**
- Chunk overlap: 20 words
- Retrieval top-k: 2
- Test questions: 10
- Embedding model: `nomic-embed-text`
- LLM: `llama3.1:8b`

### Key Observation

The 100-word chunk configuration achieved 100% on retrieval hit rate, factual accuracy, and category accuracy in this test set.

The 30-word configuration produced one factual error, while the 50-word configuration produced one category classification error.

These results are preliminary and are based on a small synthetic contract and a 10-question evaluation set.

## Permission Isolation

ClauseGuard AI uses document metadata to control access to retrieved information.

Two user roles are currently supported:

- **Employee:** Can retrieve documents marked with `access_level: public`.
- **Legal Counsel:** Can retrieve both `public` and `legal` documents.

ChromaDB metadata filtering is applied during retrieval to enforce these access restrictions.

A test using a confidential legal document confirmed that:
- Employees could not retrieve the legal-only liability information.
- Legal Counsel could retrieve the restricted document.

This is a prototype-level access control implementation. Production deployment would require authenticated identities and trusted server-side role assignment.

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- Git
- [Ollama](https://ollama.com/download) installed and running locally

**Note:** Ollama is a separate application. It is not installed through `requirements.txt`. The project currently uses Ollama for local LLM inference and embedding generation.

### 1. Clone the repository

```bash
git clone https://github.com/ayushsahus2007-commits/ClauseGuard-AI.git
cd ClauseGuard-AI
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start Ollama

Make sure Ollama is installed and running.

Pull the required models:

```bash
ollama pull llama3.1:8b
ollama pull nomic-embed-text
```

### 5. Build the vector database

```bash
python vector_store.py
```

### 6. Run the evaluation

```bash
python evaluate_retrieval.py
```