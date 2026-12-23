
# InsureEase AI 🏥

### AI-Powered Health Insurance Assistant for India

InsureEase AI is an intelligent health insurance decision-support platform that helps users understand, explore, compare, and evaluate health insurance policies using Artificial Intelligence and Retrieval-Augmented Generation (RAG).

The platform simplifies complex insurance documents, extracts relevant policy information, provides evidence-backed comparisons, and recommends plans based on user-defined requirements.

---

## Overview

Health insurance policies often contain complex terminology, exclusions, waiting periods, sub-limits, and conditions that make it difficult for individuals to understand their actual coverage.

InsureEase AI addresses this problem through a combination of document intelligence, semantic search, structured policy information extraction, and evidence-based recommendation algorithms.

The system focuses on Indian health insurance policies and supports both curated insurance products and user-uploaded policy documents.

---

## Key Features

### 1. AI Insurance Assistant
- Ask questions about health insurance policies using natural language.
- Retrieve relevant information from policy documents.
- Generate easy-to-understand explanations.
- Display supporting document references and page numbers.
- Identify missing or insufficient information instead of generating unsupported answers.

### 2. Policy Document Upload
- Upload health insurance policy PDFs.
- Extract text from uploaded documents.
- Split documents into searchable chunks.
- Generate semantic embeddings.
- Store document information and embeddings in PostgreSQL with pgvector.
- Query uploaded documents independently.

### 3. Insurance Plan Comparison
- Compare multiple health insurance products.
- Display extracted policy features.
- Preserve multiple evidence records for individual features.
- Distinguish between base, optional, conditional, and variant-specific benefits.
- Display supporting evidence and source-page references.
- Include only human-verified features in comparisons.

### 4. Intelligent Plan Recommendations
- Evaluate insurance plans against user requirements.
- Support sum insured and treatment-related preferences.
- Calculate match scores using verified policy evidence.
- Display evidence coverage separately from match scores.
- Identify matched and unassessed criteria.
- Avoid interpreting missing information as proof that a policy does not cover a benefit.

### 5. Evidence Verification
- Extract structured features from policy documents.
- Store extracted information with source references.
- Maintain verification statuses:
  - Pending
  - Verified
  - Rejected
- Require human verification before extracted features influence comparisons and recommendations.

---

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| Vector Database | pgvector |
| Embedding Model | sentence-transformers/all-MiniLM-L6-v2 |
| Document Processing | PyMuPDF |
| LLM Integration | OpenRouter |
| Semantic Search | Vector similarity search |
| Testing | Pytest |
| Infrastructure | Docker |

---

## System Architecture

```text
                 USER
                  |
                  v
          React + TypeScript
                  |
                  v
             FastAPI
                  |
       +----------+----------+
       |          |          |
       v          v          v
  AI Assistant  Document  Recommendation
     / RAG       Upload      Engine
       |          |          |
       v          v          v
  Embeddings   PDF Text   Verified Policy
  + Retrieval  Extraction   Features
       |          |          |
       +----------+----------+
                  |
                  v
          PostgreSQL
             + pgvector
                  |
                  v
          OpenRouter LLM
```

---

## Project Structure

```text
10_InsureEase_RAG/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── rag/
│   │   ├── recommendation/
│   │   ├── schemas/
│   │   └── services/
│   │
│   ├── tests/
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.ts
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── uploads/
│
├── docs/
│
├── .gitignore
└── README.md
```

---

## Getting Started

### Prerequisites

Install the following:

- Python 3.11+
- Node.js and npm
- Docker Desktop
- PostgreSQL with pgvector support
- An OpenRouter API key

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/InsureEase_AI.git

cd InsureEase_AI
```

Replace `YOUR_USERNAME` with your GitHub username.

### 2. Start PostgreSQL

The project uses PostgreSQL with pgvector.

Start the database using the provided Docker configuration.

Ensure the database, username, password, and port match your backend configuration.

Do not delete the database volume when restarting the application.

### 3. Configure the Backend

Navigate to the backend:

```bash
cd backend
```

Create a `.env` file with the required configuration:

```env
DATABASE_URL=postgresql://USERNAME:PASSWORD@localhost:5433/insureease
OPENROUTER_API_KEY=YOUR_API_KEY
```

Use the actual environment variable names and configuration from your project.

Install dependencies:

```bash
pip install -r requirements.txt
```

### 4. Start the Backend

```bash
python -m uvicorn app.main:app --reload
```

Backend:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

### 5. Configure the Frontend

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Frontend:

http://localhost:5173

---

## Recommendation Methodology

InsureEase AI uses verified policy features to evaluate insurance products against user requirements.

The recommendation engine considers:

1. User-defined requirements.
2. Available verified policy features.
3. Feature applicability.
4. Evidence availability.
5. Treatment-specific limits and conditions.

### Scoring Approach

The match score is calculated using assessed criteria:

```text
Match Score =
(Matched Criteria / Assessed Criteria) × 100
```

Evidence coverage is calculated separately:

```text
Evidence Coverage =
(Assessed Criteria / Total Requested Criteria) × 100
```

An important distinction:

A policy with insufficient evidence is not automatically considered unsuitable.

Missing information is classified as unassessed rather than treated as a negative match.

Optional and conditional benefits are also handled separately from standard base-policy benefits.

---

## Data Processing Pipeline

The document processing workflow follows these stages:

```text
Policy PDF
    |
    v
Text Extraction
    |
    v
Document Chunking
    |
    v
Embedding Generation
    |
    v
Vector Storage
    |
    v
Semantic Retrieval
    |
    v
LLM-Based Explanation
```

A separate structured extraction workflow processes policy information:

```text
Policy Chunks
     |
     v
Feature Extraction
     |
     v
Schema Validation
     |
     v
Evidence Verification
     |
     v
Verified Policy Features
     |
     v
Comparison & Recommendation
```

---

## API Documentation

The backend exposes REST APIs through FastAPI.

Interactive documentation is available at:

http://127.0.0.1:8000/docs

Main functional API areas include:

| Module | Purpose |
|---|---|
| RAG | Policy question answering |
| Documents | PDF upload and document management |
| Feature Extraction | Structured policy feature extraction |
| Comparison | Insurance plan comparison |
| Recommendations | Requirement-based plan evaluation |

---

## Testing

### Backend Tests

Run from the backend directory:

```bash
python -m pytest -v
```

Current validation:

- 8 backend tests passed.

### Frontend Production Build

Run from the frontend directory:

```bash
npm run build
```

The production build has been successfully validated.

---

## Privacy and Security

- API keys and credentials must remain in environment variables.
- `.env` files must never be committed to GitHub.
- Uploaded policy documents and local datasets should remain private.
- User-uploaded policies should be treated independently from curated products.
- Extracted policy information must be verified before influencing recommendations.
- Insurance decisions should always be checked against official policy documents and applicable policy schedules.

---

## Important Disclaimer

InsureEase AI is an educational and informational decision-support project.

It does not provide official insurance advice, guarantee policy eligibility, or replace the insurer's policy wording, Customer Information Sheet, policy schedule, or Certificate of Insurance.

Users should verify coverage, exclusions, waiting periods, sub-limits, and other conditions with the insurer before purchasing or relying on a policy.

---

## Current Project Status

**Local demonstration version**

| Component | Status |
|---|---|
| AI Assistant / RAG | Completed |
| PDF Document Ingestion | Completed |
| Document Management | Completed |
| Policy Feature Extraction | Completed |
| Evidence Verification | Completed |
| Insurance Plan Comparison | Completed |
| Recommendation Engine | Completed |
| Backend Testing | 8 Tests Passed |
| Frontend Production Build | Passed |

---

## Future Improvements

- Expand the curated insurance product database.
- Improve automated policy feature extraction.
- Add more comprehensive recommendation criteria.
- Improve policy exclusion and waiting-period analysis.
- Introduce additional evaluation metrics for RAG quality.
- Expand document verification and audit capabilities.

---

## Author

**Abhinav Kumar**

GitHub: https://github.com/Abhinav001-glitch

---

*Built as an AI/ML project exploring Retrieval-Augmented Generation, document intelligence, semantic search, and evidence-based decision support for Indian health insurance.*
