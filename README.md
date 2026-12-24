# InsureEase AI 🛡️

### AI-Powered Health Insurance Assistant for India

InsureEase AI is an AI-powered health insurance decision-support platform that helps users understand, explore, compare, and evaluate Indian health insurance policies using Artificial Intelligence and Retrieval-Augmented Generation (RAG).

The project combines document intelligence, semantic search, evidence-grounded question answering, structured policy features, and policy comparison to make complex health insurance documents easier to understand.

> **Project status:** Local demonstration and evaluation project. The application is designed to run locally and is not currently deployed as a public service.

---

## Application Screenshots

| Dashboard | AI Assistant |
|---|---|
| ![Dashboard](screenshots/1_dashboard.png) | ![AI Assistant](screenshots/2_ai_assistant.png) |
| **Plan Comparison** | **Recommendations** |
| ![Plan Comparison](screenshots/3_plan_comparison.png) | ![Recommendations](screenshots/4_recommendation.png) |
| **Recommendation Results** | **My Documents** |
| ![Recommendation Results](screenshots/5_recommendation_result.png) | ![My Documents](screenshots/6_my_document.png) |

---

## 1. Project Overview

Choosing health insurance in India can be difficult because policy documents contain lengthy clauses, exclusions, waiting periods, coverage conditions, sub-limits, and optional benefits.

InsureEase AI addresses this problem by combining a document-based RAG pipeline with structured policy intelligence.

Users can:

- Ask natural-language questions about supported insurance policies.
- Receive answers grounded in retrieved policy evidence.
- Inspect the source document and page associated with retrieved evidence.
- Compare policy features across supported insurers.
- Explore waiting periods, room-rent restrictions, co-payments, deductibles, restoration benefits, and cumulative bonuses.
- Upload insurance documents for feature extraction.
- Review extracted policy features and their verification status.
- Generate policy recommendations using structured policy information.

The system is intended to support policy understanding. It does not replace the official policy contract, an insurer's confirmation, or professional insurance advice.

## 2. Supported Insurance Products

The current knowledge base covers four Indian health insurance products.

| Insurer | Product | Policy UIN |
|---|---|---|
| Care Health Insurance | Care Supreme | `CHIHLIP27061V032627` |
| HDFC ERGO | my: Optima Secure | `HDFHLIP26058V082526` |
| Star Health | Star Comprehensive Insurance Policy | `SHAHLIP26044V092526` |
| Niva Bupa | ReAssure 2.0 | `NBHHLIP27054V032627` |

**Important:** Insurance products and policy wordings can change. The UIN and document version must be checked before using any extracted information to make a real insurance decision.

## 3. Key Features

### AI-Powered Policy Assistant
- Natural-language questions about health insurance policies.
- Retrieval-Augmented Generation using policy document evidence.
- Source-aware responses with document and page references.
- Support for uploaded policy documents.

### Policy Comparison
- Side-by-side comparison of supported products.
- Structured feature comparison.
- Comparison of waiting periods and important policy conditions.

### Recommendation Engine
- Waiting-period comparison.
- Room-rent comparison.
- Co-payment comparison.
- Deductible comparison.
- Restoration-benefit comparison.
- Cumulative-bonus comparison.
- Recommendation generation using available policy information.

### Document Intelligence
- PDF document upload.
- Uploaded document processing.
- Automated policy-feature extraction.
- Feature review and verification workflow.

### Retrieval Evaluation
- Development retrieval benchmark.
- Separate held-out retrieval benchmark.
- Hit Rate@K, Recall@K, and Mean Reciprocal Rank.
- Answer-quality evaluation using an LLM judge.
- Manual evidence audit of held-out questions.

## 4. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| Vector Search | pgvector |
| Embedding Model | `sentence-transformers/all-MiniLM-L6-v2` |
| Embedding Dimension | 384 |
| LLM | `ibm-granite/granite-4.2-8b` |
| LLM Provider | OpenRouter |
| PDF Processing | PyMuPDF |
| Data Processing | Python, NumPy |
| Database Access | Psycopg |
| Containerization | Docker |
| Evaluation | Custom Python retrieval and answer-evaluation scripts |

## 5. System Architecture

The application follows a modular architecture.

```text
                    React + TypeScript
                     Frontend (Vite)
                            |
                            | HTTP API
                            |
                     FastAPI Backend
                            |
              +-------------+-------------+
              |             |             |
          RAG Engine   Recommendation   Document
                         Engine         Intelligence
              |             |             |
              +-------------+-------------+
                            |
                   PostgreSQL + pgvector
                            |
                  Policy Document Chunks
                            |
                  Semantic Vector Search
                            |
                   Retrieved Evidence
                            |
                  Granite LLM Generation
                            |
                   Grounded Response
```

### RAG Pipeline

1. The user submits a natural-language question.
2. The backend generates a query embedding using `all-MiniLM-L6-v2`.
3. pgvector retrieves relevant policy-document chunks.
4. Retrieved evidence is passed to the language model.
5. The model generates an answer using the available context.
6. The response includes source information for evidence inspection.

### Document Processing Pipeline

1. Read source policy PDFs.
2. Extract text and page-level metadata.
3. Divide extracted content into overlapping chunks.
4. Generate normalized vector embeddings.
5. Load chunks and embeddings into PostgreSQL.
6. Add targeted structured evidence chunks where required.
7. Seed verified structured policy features.

## 6. Repository Structure

```text
InsureEase-AI/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── rag.py
│   │   │   ├── recommendations.py
│   │   │   ├── documents.py
│   │   │   └── policy_features.py
│   │   │
│   │   ├── rag/
│   │   ├── recommendation/
│   │   ├── schemas/
│   │   └── services/
│   │
│   ├── scripts/
│   │   ├── create_schema.sql
│   │   ├── create_policy_intelligence_schema.sql
│   │   ├── seed_insurance_products.sql
│   │   ├── extract_pdfs.py
│   │   ├── chunk_documents.py
│   │   ├── generate_embeddings.py
│   │   ├── load_embeddings.py
│   │   └── seed_verified_features.py
│   │
│   ├── evaluation/
│   │   ├── extract_hdfc_tables.py
│   │   ├── embed_hdfc_tables.py
│   │   ├── insert_hdfc_table_chunks.py
│   │   ├── extract_niva_chunks.py
│   │   ├── embed_niva_chunks.py
│   │   ├── insert_niva_chunks.py
│   │   ├── extract_star_chunks.py
│   │   ├── embed_star_chunks.py
│   │   ├── insert_star_chunks.py
│   │   ├── run_evaluation.py
│   │   ├── run_heldout_evaluation.py
│   │   └── run_answer_evaluation.py
│   │
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── ...
│
├── data/
│   ├── raw/
│   │   ├── care_health/
│   │   ├── hdfc_ergo/
│   │   ├── niva_bupa/
│   │   └── star_health/
│   │
│   └── processed/
│
├── screenshots/
│   ├── 1_dashboard.png
│   ├── 2_ai_assistant.png
│   ├── 3_plan_comparison.png
│   ├── 4_recommendation.png
│   ├── 5_recommendation_result.png
│   └── 6_my_document.png
│
├── .env.example
├── .gitignore
├── LICENSE
└── README.md
```

Generated data, raw insurance PDFs, environment files, and other local artifacts may be excluded from version control.

## 7. Getting Started

### 7.1 Prerequisites

Install the following before starting:

- Python 3.10 or newer.
- Node.js and npm.
- Docker Desktop.
- Git.
- An OpenRouter API key.
- Sufficient local storage for PDF documents, embeddings, and the database.

The project uses a local PostgreSQL database with the pgvector extension.

### 7.2 Clone the Repository

```bash
git clone https://github.com/Abhinav001-glitch/InsureEase-AI.git
cd InsureEase-AI
```

### 7.3 Configure Environment Variables

Create the root environment file:

```bash
cp .env.example .env
```

Create the backend environment file:

```bash
cd backend
cp .env.example .env
```

Configure the backend `.env` file:

```env
DATABASE_URL=postgresql://insureease_user:YOUR_PASSWORD@localhost:5433/insureease

OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=ibm-granite/granite-4.2-8b
```

Replace the database password and API key with your own values.

Do not commit `.env` files or expose API keys publicly.

### 7.4 Install Dependencies

Install backend dependencies first:

```bash
pip install -r requirements.txt
```

Then open another terminal at the repository root and install frontend dependencies:

```bash
cd frontend
npm install
```

Dependency installation should be completed before database ingestion.

### 7.5 Start PostgreSQL with pgvector

Start Docker Desktop.

From the repository root, start the PostgreSQL service using the project's Docker Compose configuration:

```bash
docker compose up -d
```

The configured local database connection is:

| Setting | Value |
|---|---|
| Container | `insureease-db` |
| Database | `insureease` |
| Port | `5433` |
| PostgreSQL container port | `5432` |
| User | `insureease_user` |
| Vector extension | pgvector |

Check that the database container is running:

```bash
docker ps
```

### 7.6 Initialize the Database

Run the SQL files in the following exact order from the `backend` directory.

**1. Create the core database schema**

```powershell
Get-Content .\scripts\create_schema.sql -Raw | docker exec -i insureease-db psql -U insureease_user -d insureease
```

**2. Create the policy intelligence schema**

```powershell
Get-Content .\scripts\create_policy_intelligence_schema.sql -Raw | docker exec -i insureease-db psql -U insureease_user -d insureease
```

**3. Seed the insurance products**

```powershell
Get-Content .\scripts\seed_insurance_products.sql -Raw | docker exec -i insureease-db psql -U insureease_user -d insureease
```

These commands are written for PowerShell. If your Docker container uses a different PostgreSQL username or database name, adjust the `psql` arguments to match your configuration.

### 7.7 Download the Source Insurance Documents

The original insurance PDFs are intentionally excluded from this Git repository. They must be obtained separately from the insurers' official websites.

Use these official sources:

| Insurer | Official document source |
|---|---|
| Care Health Insurance | [Care Supreme brochures](https://www.careinsurance.com/health-insurance-brochure.html) and [Customer Information Sheets](https://www.careinsurance.com/customer-information-sheet.html) |
| HDFC ERGO | [Health policy wordings](https://www.hdfcergo.com/download/policy-wordings/health), [health brochures](https://www.hdfcergo.com/download/brochure/health), and [download centre](https://www.hdfcergo.com/Download) |
| Niva Bupa | [ReAssure 2.0 product page and downloads](https://www.nivabupa.com/family-health-insurance-plans/reassurev2-insurance.html) |
| Star Health | [Official health insurance downloads](https://www.starhealth.in/downloads/) and [Comprehensive Insurance Policy page](https://www.starhealth.in/health-insurance/comprehensive-health-insurance/) |

For each product, obtain these three document types:

1. Product brochure.
2. Customer Information Sheet (CIS).
3. Policy wording.

Check that the documents correspond to the product and UIN listed in Section 2. Do not substitute a similarly named product or an older policy version without checking its UIN.

Place the PDFs in the following exact folders and use the expected filenames:

```text
data/
└── raw/
    ├── care_health/
    │   ├── brochure.pdf
    │   ├── customer_information_sheet.pdf
    │   └── policy_wording.pdf
    │
    ├── hdfc_ergo/
    │   ├── brochure.pdf
    │   ├── customer_information_sheet.pdf
    │   └── policy_wording.pdf
    │
    ├── niva_bupa/
    │   ├── brochure.pdf
    │   ├── customer_information_sheet.pdf
    │   └── policy_wording.pdf
    │
    └── star_health/
        ├── brochure.pdf
        ├── customer_information_sheet.pdf
        └── policy_wording.pdf
```

The ingestion scripts expect these folder names and filenames. Keep them unchanged unless you also update the corresponding script configuration.

### 7.8 Run the Main PDF Ingestion Pipeline

Run all commands from the `backend` directory.

**Step 1 — Extract text from PDFs**

```bash
python .\scripts\extract_pdfs.py
```

This extracts text and page-level metadata from the source PDFs.

**Step 2 — Create document chunks**

```bash
python .\scripts\chunk_documents.py
```

This creates overlapping text chunks for semantic retrieval.

**Step 3 — Generate embeddings**

```bash
python .\scripts\generate_embeddings.py
```

The embedding model is:

```text
sentence-transformers/all-MiniLM-L6-v2
```

The generated embeddings have 384 dimensions.

**Step 4 — Load embeddings into PostgreSQL**

```bash
python .\scripts\load_embeddings.py
```

This loads document chunks, embeddings, and associated metadata into the vector database.

### 7.9 Add Targeted Structured Evidence Chunks

After the main PDF ingestion pipeline, run the insurer-specific structured extraction scripts.

These scripts create focused evidence chunks for selected policy clauses and tables that benefit from more targeted retrieval.

Run the following commands from the `backend` directory.

**HDFC ERGO — my: Optima Secure**

```bash
python .\evaluation\extract_hdfc_tables.py
python .\evaluation\embed_hdfc_tables.py
python .\evaluation\insert_hdfc_table_chunks.py
```

**Niva Bupa — ReAssure 2.0**

```bash
python .\evaluation\extract_niva_chunks.py
python .\evaluation\embed_niva_chunks.py
python .\evaluation\insert_niva_chunks.py
```

**Star Health — Star Comprehensive**

```bash
python .\evaluation\extract_star_chunks.py
python .\evaluation\embed_star_chunks.py
python .\evaluation\insert_star_chunks.py
```

Each insurer pipeline follows the same sequence:

1. Extract structured evidence from specified source pages.
2. Generate normalized embeddings.
3. Insert or update the structured chunks in PostgreSQL.

The extraction scripts validate selected source wording before generating chunks.

### 7.10 Seed Verified Policy Features

Run this step after the document and structured evidence ingestion:

```bash
python .\scripts\seed_verified_features.py
```

The script imports the verified policy-feature dataset into the policy intelligence tables.

To check the operation without writing to the database:

```bash
python .\scripts\seed_verified_features.py --dry-run
```

The seed script validates the expected feature count before proceeding.

### 7.11 Start the Backend

From the `backend` directory:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend URL:

```text
http://127.0.0.1:8000
```

Health check:

```text
http://127.0.0.1:8000/health
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 7.12 Start the Frontend

From the `frontend` directory:

```bash
npm run dev
```

Open the application:

```text
http://localhost:5173
```

The frontend is configured to communicate with the local FastAPI backend.

## 8. Dataset and Knowledge Base

The knowledge base is built from official product documents for four insurance providers.

Each insurer has three primary document categories:

- Brochure.
- Customer Information Sheet.
- Policy wording.

The original PDF documents are processed into page-aware text chunks and embedded using `all-MiniLM-L6-v2`.

### Source Document Handling

Raw source PDFs are not included in the repository because they are third-party insurer materials.

Users must obtain the documents from the official sources listed in Section 7.7 and place them in the expected local folders.

The processed data directory contains generated artifacts such as:

- Extracted document text.
- Chunked document data.
- Embedding arrays.
- Embedding metadata.
- Structured insurer-specific evidence.
- Verified policy-feature exports.

These artifacts are generated locally during ingestion and are not all committed to version control.

## 9. Recommendation Methodology

The recommendation module uses structured policy information to compare important health insurance benefits and conditions.

The current comparison categories include:

| Category | Purpose |
|---|---|
| Waiting Periods | Compare initial, specified disease, and pre-existing disease waiting periods |
| Room Rent | Examine room-rent limits and applicable restrictions |
| Co-payments | Compare the share of eligible expenses payable by the policyholder |
| Deductibles | Compare deductible conditions |
| Restoration | Examine restoration-related benefits |
| Cumulative Bonuses | Compare bonus-related benefits |

The system uses available verified policy features and comparison logic to generate its results.

**Important limitations:**

- Product benefits may depend on the selected variant, sum insured, add-ons, and policy schedule.
- Optional and conditional benefits should not be interpreted as automatically included.
- A comparison result does not guarantee claim approval.
- Users should verify all important conditions against the applicable policy wording and policy schedule.

## 10. RAG Evaluation

The retrieval system is evaluated using separate development and held-out question sets.

The development benchmark is used for development and tuning. The held-out benchmark is kept separate to provide an independent retrieval assessment.

### 10.1 Evaluation Metrics

| Metric | Description |
|---|---|
| Hit Rate@K | Proportion of questions for which at least one expected source appears in the top K retrieved results |
| Recall@K | Proportion of expected evidence sources retrieved within the top K results |
| MRR@K | Mean reciprocal rank of the first relevant retrieved result |

The retrieval benchmark uses Top-5 results unless otherwise stated.

### 10.2 Development Retrieval Results

The development evaluation contains 40 questions across the four supported insurers.

<details>
<summary>Development retrieval benchmark</summary>

| Metric | Original Baseline | Tuned Development Result |
|---|---:|---:|
| Hit Rate@5 | 0.575 | **0.900** |
| Recall@5 | — | **0.900** |
| MRR@5 | — | **0.668** |
| Questions with expected evidence retrieved | — | **36 / 40** |

The development Hit Rate@5 increased from 0.575 to 0.900 after retrieval improvements.

#### Development-set tuning disclosure

The tuned development configuration included:

- 32 additional structured evidence chunks:
  - HDFC ERGO: 26.
  - Niva Bupa: 4.
  - Star Health: 2.
- A `+0.16` retrieval similarity boost for HDFC table chunks.

These changes were guided by analysis of the development questions and their retrieval failures.

**This is development-set-guided tuning.** The improvement should not be interpreted as an independent generalization result. The held-out benchmark below is reported separately and was not used to guide these tuning changes.

</details>

### 10.3 Answer Quality Evaluation

Answer quality was evaluated separately from retrieval quality.

The evaluation used the following model:

```text
ibm-granite/granite-4.2-8b
```

The same model was used both to generate the answers and to act as the LLM judge.

Recorded preliminary scores:

| Evaluation Dimension | Score |
|---|---:|
| Faithfulness | 4.250 |
| Relevance | 4.350 |
| Correctness | 4.200 |
| Citation Quality | 3.550 |
| Overall | **4.088** |

Scores are reported on a five-point scale.

**Evaluation limitation:** These are preliminary LLM-judged scores, not independent human evaluation results. Because the same model generated and judged the answers, the scores may contain self-evaluation bias. Independent human review or a separate evaluation model is needed for stronger validation.

### 10.4 Held-Out Retrieval Evaluation

A separate held-out dataset contains 13 questions:

| Insurer | Questions |
|---|---:|
| Care Health | 4 |
| HDFC ERGO | 3 |
| Niva Bupa | 3 |
| Star Health | 3 |
| **Total** | **13** |

The held-out benchmark was evaluated using Top-5 retrieval.

#### Overall results

| Metric | Result |
|---|---:|
| Hit Rate@5 | 0.538 |
| Recall@5 | 0.538 |
| MRR@5 | 0.212 |
| Questions with expected source retrieved | 7 / 13 |

#### Results by insurer

| Insurer | Hit Rate@5 | Recall@5 | MRR@5 |
|---|---:|---:|---:|
| Care Health | 0.250 | 0.250 | 0.083 |
| HDFC ERGO | 0.667 | 0.667 | 0.333 |
| Niva Bupa | 0.667 | 0.667 | 0.250 |
| Star Health | 0.667 | 0.667 | 0.222 |

#### Manual evidence audit

A manual evidence audit found that 10 of 13 held-out questions (76.9%) had answerable evidence within the Top-5 retrieved chunks.

| Insurer | Manually Answerable | Answerability |
|---|---:|---:|
| Care Health | 3 / 4 | 75.0% |
| HDFC ERGO | 2 / 3 | 66.7% |
| Niva Bupa | 2 / 3 | 66.7% |
| Star Health | 3 / 3 | 100.0% |
| **Total** | **10 / 13** | **76.9%** |

Manual answerability is a reviewer assessment of whether the retrieved evidence is sufficient to answer the question. It is different from strict expected-source matching used by the retrieval metrics.

Three held-out questions were not fully answerable using the Top-5 results:

- **CARE-H01:** The retrieved evidence included the annual ₹5 lakh limit but missed the individual-basis qualification, which appeared at rank 10.
- **HDFC-H03:** The exact emergency air ambulance clause appeared at rank 10.
- **NIVA-H03:** The exact health check-up allowance figures appeared at rank 16.

The held-out retrieval results are preserved as a separate evaluation. They were not used to guide the development tuning changes.

### 10.5 Evaluation Reproducibility

Evaluation scripts are located in:

```text
backend/evaluation/
```

Main commands:

```bash
python .\evaluation\run_evaluation.py
python .\evaluation\run_heldout_evaluation.py
python .\evaluation\run_answer_evaluation.py
```

Run these from the `backend` directory after the database and required datasets have been prepared.

The development and held-out datasets serve different purposes and should remain separate when evaluating future retrieval changes.

## 11. API Reference

The FastAPI backend exposes the following main routes.

All paths below are registered directly by the application.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Backend welcome message |
| GET | `/health` | Backend health check |
| POST | `/api/rag/ask` | Ask a policy question using RAG |
| GET | `/api/recommendations/compare` | Compare supported insurance products |
| GET | `/api/recommendations/waiting-periods` | Compare waiting periods |
| GET | `/api/recommendations/room-rent` | Compare room-rent conditions |
| GET | `/api/recommendations/copayments` | Compare co-payment conditions |
| GET | `/api/recommendations/deductibles` | Compare deductibles |
| GET | `/api/recommendations/restoration` | Compare restoration benefits |
| GET | `/api/recommendations/bonuses` | Compare cumulative bonuses |
| POST | `/api/recommendations/generate` | Generate policy recommendations |
| POST | `/api/documents/upload` | Upload a policy PDF |
| GET | `/api/documents/` | List uploaded documents |
| POST | `/api/documents/{upload_id}/extract-features` | Extract features from an uploaded document |
| GET | `/api/policy-features/pending` | List pending policy features |
| PATCH | `/api/policy-features/{feature_id}/verify` | Verify or reject an extracted policy feature |

Interactive documentation is available at:

```text
http://127.0.0.1:8000/docs
```

The interactive API documentation provides request schemas and parameter details.

## 12. Testing

The backend contains tests for important application components, including:

- Feature extraction.
- Feature validation.
- Feature schema behavior.
- ICU validation.
- Retrieval.
- Vector search.
- Regression checks.

Run the backend test suite from the `backend` directory:

```bash
pytest
```

Build the frontend:

```bash
cd frontend
npm run build
```

The evaluation scripts are separate from the application unit tests and should be run independently.

## 13. Security and Privacy

This project is currently intended for local demonstration and development.

**API authentication is not implemented.**

The current API does not enforce authentication or authorization on its endpoints. This includes the policy-feature verification endpoint:

```text
PATCH /api/policy-features/{feature_id}/verify
```

Consequently, anyone who can reach the backend can potentially access its exposed API operations, including document uploads, feature extraction, and feature verification.

Additional considerations:

- Do not expose the backend directly to the public internet.
- Do not commit `.env` files or API keys.
- Do not upload real personal or sensitive insurance documents to an untrusted environment.
- Use local test documents when demonstrating the application.
- Configure authentication, authorization, upload controls, and appropriate data protection before any public deployment.

The local CORS configuration permits the Vite development frontend at:

```text
http://localhost:5173
```

CORS configuration is not an authentication or authorization mechanism.

## 14. Limitations

- The knowledge base currently covers four insurance products.
- Product information depends on the source document versions used during ingestion.
- Some policy clauses and complex tables may require targeted extraction or improved retrieval.
- Structured benefits may depend on optional covers, plan variants, and policy schedules.
- LLM-generated responses can contain errors and must be checked against source documents.
- Answer-quality scores are preliminary and use the same model for generation and judging.
- Held-out retrieval performance is lower than the tuned development performance.
- The application does not currently implement API authentication or authorization.
- The project is designed for local demonstration, not production deployment.

## 15. Future Improvements

Potential future work includes:

- Expand the knowledge base to additional Indian health insurance products.
- Improve retrieval for tables, numerical limits, and conditional clauses.
- Introduce independent human evaluation of generated answers.
- Evaluate with a separate LLM judge.
- Improve source citation precision.
- Add authentication and role-based access control.
- Add stronger document validation and upload security.
- Improve recommendation explanations and user-specific policy comparisons.
- Expand the held-out evaluation dataset.

## 16. Project Status

InsureEase AI is an active local demonstration and evaluation project.

The current implementation includes:

- A React-based frontend.
- A FastAPI backend.
- PostgreSQL with pgvector.
- A policy-document RAG pipeline.
- Structured insurance feature extraction.
- Policy comparison and recommendation endpoints.
- Uploaded-document processing.
- Development and held-out retrieval evaluation.

The project is not presented as a production-ready insurance advisory service.

## 17. Author

**Abhinav Kumar**

B.Tech Student | AI/ML and Data Science

- GitHub: [Abhinav001-glitch](https://github.com/Abhinav001-glitch)

## 18. License

The original source code in this repository is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

Third-party insurance policy documents, insurer trademarks, product names, and other externally sourced materials are not covered by the project's MIT License. They remain the property of their respective owners and are subject to their own terms and copyright restrictions.

---

**InsureEase AI — Making Indian Health Insurance Policies Easier to Understand.**