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

The RAG pipeline was evaluated using a synthetic contract and test questions across three answer categories:

- `ANSWER`: Questions with information available in the contract.
- `PARTIAL`: Questions where some information is available, but the requested detail is missing.
- `NOT_FOUND`: Questions whose answers are not available in the contract.

### 1. Chunking Strategy Comparison

The first experiment compared different chunk sizes to understand their effect on retrieval and answer generation.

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

**Key Observations:**

- All three configurations achieved a 100% retrieval hit rate.
- The 30-word configuration produced one factual error.
- The 50-word configuration produced one category classification error.
- The 100-word configuration achieved 100% across all three metrics in this test set.

These results are preliminary and are based on a small synthetic contract and a 10-question evaluation set.

### 2. Expanded 15-Question RAG Evaluation

A separate experiment expanded the test suite from 10 to 15 questions to further evaluate retrieval performance, factual correctness, and three-way answer classification.

This experiment used the 100-word chunk configuration.

#### Overall Evaluation Results

| Metric | Result |
|---|---:|
| Total Test Questions | 15 |
| Expected Clause Hit Rate | 100% (12/12) |
| Factual Answer Accuracy | 87.5% (7/8) |
| Category Accuracy | 80% (12/15) |

#### Category-wise Performance

| Category | Correct Predictions | Accuracy |
|---|---:|---:|
| ANSWER | 5/8 | 62.5% |
| PARTIAL | 4/4 | 100% |
| NOT_FOUND | 3/3 | 100% |

#### Confusion Matrix

Rows represent expected categories and columns represent predicted categories.

| Expected / Predicted | ANSWER | PARTIAL | NOT_FOUND |
|---|---:|---:|---:|
| ANSWER | 5 | 3 | 0 |
| PARTIAL | 0 | 4 | 0 |
| NOT_FOUND | 0 | 0 | 3 |

#### Average Top-1 Retrieval Distance

| Expected Category | Average Distance |
|---|---:|
| ANSWER | 0.5452 |
| PARTIAL | 0.6129 |
| NOT_FOUND | 0.7444 |

The vector database uses L2 distance. Lower distances indicate closer vector representations. These values are experimental observations, not fixed thresholds for answer classification.

#### Observations

- Retrieval achieved a 100% expected clause hit rate across all 12 retrieval checks.
- The system correctly classified all PARTIAL and NOT_FOUND questions.
- Three ANSWER questions were incorrectly classified as PARTIAL, mainly because the model added unnecessary uncertainty despite retrieving the required information.
- The system returned `NOT_FOUND` for questions about missing liability limits, legal expenses, and maximum damages.
- Factual accuracy was 87.5%, showing that successful retrieval does not always guarantee a completely correct generated answer.

#### Limitations

- The evaluation uses a small synthetic contract and 15 test questions.
- LLM responses can vary between runs.
- A 100% retrieval hit rate does not guarantee that the generated answer is factually correct.
- Further improvements are needed in distinguishing complete answers from partially answered questions.

These results represent an experimental evaluation, not a guarantee of performance on real-world legal contracts.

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

## Project Limitations and Future Improvements

ClauseGuard AI is currently a local prototype focused on learning and experimenting with RAG-based contract review.

Potential future improvements include:

- Improving ANSWER and PARTIAL classification consistency.
- Adding structured source citations for generated answers.
- Developing a contract risk review report.
- Introducing a FastAPI backend.
- Building a Streamlit user interface.
- Adding authenticated user identities and role-based authorization.
- Expanding evaluation with more contracts and diverse test questions.
- Exploring automated RAG evaluation frameworks.

**Disclaimer:** ClauseGuard AI is an experimental project for document analysis and learning. It does not provide legal advice or replace professional legal review.