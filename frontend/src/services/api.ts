import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000",
  timeout: 120000,
});

export interface RagSource {
  insurer: string;
  product: string;
  document_type: string;
  filename: string;
  page_number: number;
  similarity: number;
  text: string;
}

export interface RagResponse {
  question: string;
  answer: string;
  sources: RagSource[];
}

export interface FeatureEvidence {
  feature_key: string;
  feature_name?: string | null;
  value_text?: string | null;
  conditions?: Record<string, unknown>;
  applicability: string;
  source_page?: number | null;
  source_chunk_id?: string | null;
  evidence_text?: string | null;
  verification_status: string;
}

export interface ProductComparison {
  product_id: number;
  insurer: string;
  product_name: string;
  policy_uin?: string | null;
  features: Record<string, FeatureEvidence[]>;
}

export interface ComparisonResponse {
  products: ProductComparison[];
  compared_features: string[];
  disclaimer: string;
}

export interface Recommendation {
  product_id: number;
  product_name: string;
  score: number;
  assessed_criteria: number;
  total_requested_criteria: number;
  unassessed_criteria: string[];
  evidence_coverage_pct: number;
  matched_features: string[];
  unmatched_features: string[];
  explanation: string[];
  evidence: FeatureEvidence[];
}

export interface RecommendationResponse {
  recommendations: Recommendation[];
  disclaimer: string;
}

export interface UploadedDocument {
  upload_id: string;
  filename: string;
  insurer: string;
  product: string;
  document_type: string;
  chunk_count: number;
  uploaded_at: string;
}

export async function askQuestion(
  question: string,
  insurer?: string,
  uploadId?: string,
): Promise<RagResponse> {
  const response = await api.post("/api/rag/ask", {
    question,
    insurer: insurer || null,
    upload_id: uploadId || null,
    top_k: 5,
  });

  return response.data;
}

export async function getComparison(): Promise<ComparisonResponse> {
  const response = await api.get("/api/recommendations/compare");
  return response.data;
}

export async function getRecommendations(payload: {
  sum_insured?: number;
  treatment_requirements: {
    treatment_key: string;
    minimum_limit?: number;
  }[];
  preferred_features: string[];
  include_optional_benefits: boolean;
}): Promise<RecommendationResponse> {
  const response = await api.post(
    "/api/recommendations/generate",
    payload,
  );

  return response.data;
}

export async function getUploadedDocuments(): Promise<{
  total: number;
  documents: UploadedDocument[];
}> {
  const response = await api.get("/api/documents/");
  return response.data;
}

export async function uploadDocument(
  file: File,
  insurer: string,
  product: string,
  documentType: string,
) {
  const formData = new FormData();

  formData.append("file", file);
  formData.append("insurer", insurer);
  formData.append("product", product);
  formData.append("document_type", documentType);

  const response = await api.post(
    "/api/documents/upload",
    formData,
  );

  return response.data;
}
