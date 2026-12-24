# InsureEase AI — RAG Evaluation Report

## 1. Evaluation Overview

This report documents the retrieval and answer-quality evaluation of InsureEase AI, a Retrieval-Augmented Generation (RAG) system for Indian health-insurance policy documents.

The evaluation uses a curated dataset of 40 insurance questions covering policy features and policy-related information across four insurers:

- Care Health
- HDFC ERGO
- Star Health
- Niva Bupa

The purpose is to assess whether the system retrieves relevant policy evidence and generates answers that are faithful, relevant, correct, and properly cited.

**Important:** These results apply to the evaluated 40-question dataset. They should not be interpreted as a guarantee of performance across all insurance policies or user queries.

## 2. Evaluation Dataset and Configuration

| Parameter | Configuration |
|---|---|
| Dataset | `datasets/insurance_qa.json` |
| Number of questions | 40 |
| Retrieval Top-K | 5 |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` |
| Embedding dimensions | 384 |
| Generator model | `ibm-granite/granite-4.2-8b` |
| Evaluation framework | Custom Python evaluation scripts |

The evaluation uses the same curated question dataset for retrieval and answer-quality testing.

## 3. Retrieval Evaluation

### 3.1 Methodology

The retrieval evaluation checks whether the expected evidence appears among the five highest-ranked retrieved chunks for each question.

The following metrics are used:

- **Hit Rate@5:** Proportion of questions for which at least one expected evidence item appears in the top five results.
- **Recall@5:** Proportion of expected evidence items retrieved across the evaluated questions.
- **Mean Reciprocal Rank@5 (MRR@5):** Average reciprocal rank of the first relevant result, considering the top five results.

### 3.2 Results

| Metric | Result |
|---|---:|
| Hit Rate@5 | 0.900 |
| Recall@5 | 0.900 |
| MRR@5 | 0.668 |
| Questions evaluated | 40 |
| Questions with expected evidence retrieved | 36/40 |

### 3.3 Interpretation

The retriever successfully retrieved expected evidence for 36 of the 40 evaluation questions.

A Hit Rate@5 of 0.900 indicates that at least one expected evidence item was retrieved for 90% of the questions.

The MRR@5 of 0.668 indicates that relevant evidence is not consistently ranked first, leaving room for improvement in retrieval ranking.

Four questions did not achieve the expected retrieval result. One identified limitation is **CARE-03**, concerning the post-hospitalization period. The expected evidence specifies 180 days, but retrieval can return a less relevant policy-definition chunk instead of the evidence containing the specific duration.

## 4. Answer-Quality Evaluation

### 4.1 Methodology

The answer-quality evaluation executes the RAG pipeline against the same 40-question dataset.

Generated answers are evaluated using an LLM-based judge. Each answer receives four scores on a scale of 0–5:

- **Faithfulness:** Whether the answer is supported by the retrieved evidence.
- **Relevance:** Whether the answer addresses the question.
- **Correctness:** Whether the answer provides an accurate response.
- **Citation Quality:** Whether citations appropriately support the factual claims.

The evaluation also records an overall score.

### 4.2 Results

| Metric | Score (out of 5) |
|---|---:|
| Faithfulness | 4.250 |
| Relevance | 4.350 |
| Correctness | 4.200 |
| Citation Quality | 3.550 |
| **Overall** | **4.088** |

All 40 questions completed answer generation and evaluation successfully.

### 4.3 Interpretation

The system achieved an overall answer-quality score of 4.088/5.

Relevance received the highest score, suggesting that generated responses generally address the questions being asked.

Citation Quality received the lowest score at 3.550/5. This indicates that evidence attribution and citation precision remain important areas for improvement.

The results also show why retrieval and answer generation must be evaluated separately: a fluent and relevant answer does not necessarily mean that the underlying evidence was retrieved or cited correctly.

## 5. Prompt Improvements

The answer-generation prompt was refined to improve response precision and evidence usage.

The updated instructions emphasize:

1. Answer the exact question directly.
2. Include only details relevant to the question.
3. Distinguish base-policy benefits from optional or conditional benefits.
4. Do not infer numerical values that are not supported by evidence.
5. Place citations after factual claims.
6. Explicitly acknowledge when the retrieved evidence does not contain the requested information.
7. Keep answers concise, with a maximum of 120 words and generally 1–3 bullet points.

These changes were intended to reduce unsupported claims and improve citation quality.

## 6. Limitations and Threats to Validity

### 6.1 Limited Evaluation Dataset

The evaluation contains 40 curated questions. It does not cover every possible policy clause, product variant, customer scenario, or wording variation.

### 6.2 Generator and Judge Model

The answer generator and evaluation judge currently use the same model:

`ibm-granite/granite-4.2-8b`

This introduces a potential evaluation bias. The judge may favor response patterns similar to those produced by the generator. Therefore, answer-quality scores should be treated as preliminary rather than independent verification.

### 6.3 Retrieval Misses

Some questions remain difficult because relevant evidence is not consistently ranked within the top five retrieved chunks. CARE-03 is one identified example.

### 6.4 Citation Quality

Citation Quality scored lower than the other answer-quality dimensions. Further evaluation should examine whether citations identify the most specific supporting document and page for each factual claim.

### 6.5 Dataset-Specific Results

The reported scores describe performance on the current evaluation dataset and configuration. They should not be generalized to unseen insurers, products, documents, or questions without additional testing.

## 7. Reproducibility

Run the following commands from the `backend` directory.

**Retrieval evaluation:**

```powershell
python -m evaluation.run_evaluation
```

Output:

`evaluation/results/retrieval_evaluation.json`

**Answer-quality evaluation:**

```powershell
python -m evaluation.run_answer_evaluation
```

Output:

`evaluation/results/answer_evaluation.json`

Both evaluations use the dataset:

`evaluation/datasets/insurance_qa.json`

The answer-quality evaluation requires a valid OpenRouter API configuration in the backend environment.

## 8. Conclusion

The evaluation demonstrates that InsureEase AI can retrieve expected policy evidence for most questions in the curated dataset and generate answers with promising preliminary quality scores.

The retrieval evaluation achieved a Hit Rate@5 of 0.900, while answer generation achieved an overall judge score of 4.088/5.

The main areas requiring further attention are retrieval ranking, evidence-specific citations, and independent answer-quality evaluation.

Overall, the results provide an initial quantitative assessment of the InsureEase AI RAG pipeline and a reproducible baseline for future improvements.