
import { useEffect, useState } from "react";
import axios from "axios";

import {
  ArrowRight,
  CheckCircle2,
  ChevronRight,
  CircleHelp,
  FileText,
  LayoutDashboard,
  LoaderCircle,
  Menu,
  MessageSquare,
  Plus,
  RefreshCw,
  Send,
  ShieldCheck,
  SlidersHorizontal,
  UploadCloud,
  X,
} from "lucide-react";

import {
  askQuestion,
  getComparison,
  getRecommendations,
  getUploadedDocuments,
  uploadDocument,
  type ComparisonResponse,
  type RagResponse,
  type RecommendationResponse,
  type UploadedDocument,
} from "./services/api";

type Page =
  | "dashboard"
  | "assistant"
  | "compare"
  | "recommend"
  | "documents";

const navigation = [
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
  { id: "assistant", label: "AI Assistant", icon: MessageSquare },
  { id: "compare", label: "Compare plans", icon: SlidersHorizontal },
  { id: "recommend", label: "Recommendations", icon: CheckCircle2 },
  { id: "documents", label: "My documents", icon: FileText },
] as const;

const formatDate = (value: string) =>
  new Date(value).toLocaleDateString("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });

function getErrorMessage(error: unknown, fallback: string): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail;

    if (typeof detail === "string") {
      return detail;
    }

    if (error.code === "ECONNABORTED") {
      return "The request timed out. Please try again.";
    }

    return error.message || fallback;
  }

  if (error instanceof Error) {
    return error.message;
  }

  return fallback;
}

function App() {
  const [page, setPage] = useState<Page>("dashboard");
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const [comparison, setComparison] =
    useState<ComparisonResponse | null>(null);

  const [documents, setDocuments] = useState<UploadedDocument[]>([]);
  const [loadingDashboard, setLoadingDashboard] = useState(true);
  const [error, setError] = useState("");

  const refreshDashboard = async () => {
    setLoadingDashboard(true);
    setError("");

    try {
      const [comparisonData, documentData] = await Promise.all([
        getComparison(),
        getUploadedDocuments(),
      ]);

      setComparison(comparisonData);
      setDocuments(documentData.documents);
    } catch (err) {
      setError(
        getErrorMessage(
          err,
          "Unable to connect to the backend. Make sure the FastAPI server is running."
        )
      );
    } finally {
      setLoadingDashboard(false);
    }
  };

  useEffect(() => {
    void refreshDashboard();
  }, []);

  const navigate = (next: Page) => {
    setPage(next);
    setSidebarOpen(false);
    setError("");
  };

  const currentLabel =
    navigation.find((item) => item.id === page)?.label ?? "Dashboard";

  return (
    <div className="app-shell">
      {sidebarOpen && (
        <button
          className="mobile-overlay"
          aria-label="Close navigation"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      <aside className={`sidebar ${sidebarOpen ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-mark">
            <ShieldCheck size={23} />
          </div>

          <div>
            <div className="brand-name">InsureEase</div>
            <div className="brand-subtitle">Health insurance guide</div>
          </div>

          <button
            className="sidebar-close"
            onClick={() => setSidebarOpen(false)}
            aria-label="Close menu"
          >
            <X size={19} />
          </button>
        </div>

        <nav className="nav-list">
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.id}
                className={`nav-item ${
                  page === item.id ? "nav-active" : ""
                }`}
                onClick={() => navigate(item.id)}
              >
                <Icon size={19} strokeWidth={1.8} />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <div className="local-status">
            <span />
            Local workspace
          </div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="mobile-menu"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open menu"
            >
              <Menu size={21} />
            </button>

            <div>
              <h1>{currentLabel}</h1>
            </div>
          </div>

          <div className="topbar-right">
            <span className="environment-pill">Local demo</span>
          </div>
        </header>

        <div className="page-content">
          {error && (
            <div className="alert alert-error">
              <CircleHelp size={18} />
              {error}

              <button
                onClick={() => setError("")}
                aria-label="Dismiss"
              >
                <X size={16} />
              </button>
            </div>
          )}

          {page === "dashboard" && (
            <Dashboard
              comparison={comparison}
              documents={documents}
              loading={loadingDashboard}
              onNavigate={navigate}
              onRefresh={refreshDashboard}
            />
          )}

          {page === "assistant" && <Assistant documents={documents} />}

          {page === "compare" && (
            <ComparePlans
              comparison={comparison}
              loading={loadingDashboard}
              onRefresh={refreshDashboard}
            />
          )}

          {page === "recommend" && <Recommendations />}

          {page === "documents" && (
            <Documents
              documents={documents}
              onRefresh={refreshDashboard}
              onError={setError}
            />
          )}
        </div>
      </main>
    </div>
  );
}

function Dashboard({
  comparison,
  documents,
  loading,
  onNavigate,
  onRefresh,
}: {
  comparison: ComparisonResponse | null;
  documents: UploadedDocument[];
  loading: boolean;
  onNavigate: (page: Page) => void;
  onRefresh: () => void;
}) {
  const products = comparison?.products ?? [];

  return (
    <>
      <section className="welcome-section">
        <div>
          <h2>
            Understand your cover.
            <br />
            Choose with confidence.
          </h2>

          <p>
            Explore policy details, ask questions in plain language, and
            compare health insurance plans using documented evidence.
          </p>

          <button
            className="primary-button"
            onClick={() => onNavigate("assistant")}
          >
            Ask the AI assistant <ArrowRight size={17} />
          </button>
        </div>
      </section>

      <div className="section-heading">
        <div>
          <h3>Your workspace</h3>
          <p>A quick overview of your insurance research.</p>
        </div>

        <button className="icon-text-button" onClick={onRefresh}>
          <RefreshCw size={15} /> Refresh
        </button>
      </div>

      <div className="stats-grid">
        <StatCard
          label="Curated plans"
          value={loading ? "—" : String(products.length)}
          note="Available to compare"
        />

        <StatCard
          label="Your documents"
          value={loading ? "—" : String(documents.length)}
          note="Uploaded policy files"
        />

        <StatCard
          label="Evidence records"
          value={
            loading
              ? "—"
              : String(
                  products.reduce(
                    (sum, p) =>
                      sum + Object.values(p.features).flat().length,
                    0
                  )
                )
          }
          note="Verified policy features"
        />
      </div>

      <div className="dashboard-grid">
        <section className="panel quick-panel">
          <div className="panel-heading">
            <div>
              <h3>Get started</h3>
              <p>What would you like to do today?</p>
            </div>
          </div>

          <button
            className="quick-action"
            onClick={() => onNavigate("assistant")}
          >
            <div>
              <strong>Ask about a policy</strong>
              <span>
                Understand exclusions, waiting periods and benefits.
              </span>
            </div>
            <ArrowRight size={17} />
          </button>

          <button
            className="quick-action"
            onClick={() => onNavigate("compare")}
          >
            <div>
              <strong>Compare insurance plans</strong>
              <span>
                Review features and supporting policy evidence.
              </span>
            </div>
            <ArrowRight size={17} />
          </button>

          <button
            className="quick-action"
            onClick={() => onNavigate("recommend")}
          >
            <div>
              <strong>Find a suitable match</strong>
              <span>
                Evaluate plans against your stated requirements.
              </span>
            </div>
            <ArrowRight size={17} />
          </button>
        </section>

        <section className="panel plans-panel">
          <div className="panel-heading">
            <div>
              <h3>Available plans</h3>
              <p>Plans in your comparison database.</p>
            </div>

            <button
              className="text-link"
              onClick={() => onNavigate("compare")}
            >
              View all
            </button>
          </div>

          {loading ? (
            <Loading />
          ) : products.length === 0 ? (
            <EmptyState text="No curated plans were found." />
          ) : (
            <div className="mini-plan-list">
              {products.slice(0, 4).map((product) => (
                <div className="mini-plan" key={product.product_id}>
                  <div className="insurer-avatar">
                    {product.insurer.slice(0, 1).toUpperCase()}
                  </div>

                  <div>
                    <strong>{product.product_name}</strong>
                    <span>{product.insurer}</span>
                  </div>

                  <ChevronRight size={16} />
                </div>
              ))}
            </div>
          )}
        </section>
      </div>

      <div className="disclaimer-line">
        <ShieldCheck size={15} />
        InsureEase provides informational assistance, not a guarantee of
        coverage or claim approval.
      </div>
    </>
  );
}

function StatCard({
  label,
  value,
  note,
}: {
  label: string;
  value: string;
  note: string;
}) {
  return (
    <div className="stat-card">
      <div className="stat-top">{label}</div>
      <div className="stat-value">{value}</div>
      <div className="stat-note">{note}</div>
    </div>
  );
}


function Assistant({ documents }: { documents: UploadedDocument[] }) {
  const [question, setQuestion] = useState("");
  const [insurer, setInsurer] = useState("");
  const [mode, setMode] = useState<"curated" | "uploaded">("curated");
  const [selectedUploadId, setSelectedUploadId] = useState("");
  const [result, setResult] = useState<RagResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const submit = async (value?: string) => {
    const prompt = (value ?? question).trim();

    if (prompt.length < 3 || loading) return;

    if (mode === "uploaded" && !selectedUploadId) {
      setError("Please select an uploaded document first.");
      return;
    }

    setQuestion(prompt);
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await askQuestion(
        prompt,
        mode === "curated" ? insurer || undefined : undefined,
        mode === "uploaded" ? selectedUploadId : undefined
      );

      setResult(response);
    } catch (err) {
      setError(
        getErrorMessage(err, "Unable to process your question.")
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="content-narrow">
      <div className="page-intro">
        <h2>Ask anything about health insurance.</h2>

        <p>
          Get plain-language answers grounded in your indexed policy
          documents, with source references where available.
        </p>
      </div>

      <section className="panel assistant-panel">
        <div className="assistant-heading">
          <div>
            <strong>InsureEase assistant</strong>
            <span>
              <span className="online-dot" /> Ready to help
            </span>
          </div>
        </div>

        <label className="field-label" htmlFor="rag-mode">
          Search in
        </label>

        <select
          id="rag-mode"
          value={mode}
          onChange={(e) => {
            setMode(e.target.value as "curated" | "uploaded");
            setResult(null);
            setError("");
          }}
        >
          <option value="curated">Curated policy library</option>
          <option value="uploaded">Specific uploaded document</option>
        </select>

        {mode === "curated" ? (
          <>
            <label className="field-label" htmlFor="insurer-filter">
              Filter by insurer <span>Optional</span>
            </label>

            <select
              id="insurer-filter"
              value={insurer}
              onChange={(e) => setInsurer(e.target.value)}
            >
              <option value="">All indexed insurers</option>
              <option value="care_health">Care Health</option>
              <option value="hdfc_ergo">HDFC ERGO</option>
              <option value="star_health">Star Health</option>
              <option value="niva_bupa">Niva Bupa</option>
            </select>
          </>
        ) : (
          <>
            <label className="field-label" htmlFor="uploaded-document">
              Select uploaded document
            </label>

            <select
              id="uploaded-document"
              value={selectedUploadId}
              onChange={(e) => {
                setSelectedUploadId(e.target.value);
                setResult(null);
                setError("");
              }}
            >
              <option value="">Choose a document</option>

              {documents.map((doc) => (
                <option key={doc.upload_id} value={doc.upload_id}>
                  {doc.filename} — {doc.insurer} / {doc.product}
                </option>
              ))}
            </select>

            {documents.length === 0 && (
              <p className="muted-copy">
                No uploaded documents found. Upload a PDF in My documents
                first.
              </p>
            )}

            {selectedUploadId && (
              <p className="field-hint">
                Answers will be retrieved only from the selected document.
              </p>
            )}
          </>
        )}

        <label className="field-label" htmlFor="question-input">
          Your question
        </label>

        <textarea
          id="question-input"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder={
            mode === "uploaded"
              ? "Ask something about your selected PDF..."
              : "For example: What is the pre-hospitalization coverage under Care Supreme?"
          }
          rows={4}
          onKeyDown={(e) => {
            if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
              void submit();
            }
          }}
        />

        <div className="composer-footer">
          <span>Ctrl + Enter to submit</span>

          <button
            className="primary-button"
            disabled={
              loading ||
              question.trim().length < 3 ||
              (mode === "uploaded" && !selectedUploadId)
            }
            onClick={() => void submit()}
          >
            {loading ? (
              <LoaderCircle className="spin" size={17} />
            ) : (
              <Send size={16} />
            )}
            Ask question
          </button>
        </div>

        {error && <div className="inline-error">{error}</div>}
      </section>

      {!result && !loading && (
        <div className="suggestions">
          <span>Try asking</span>

          {[
            "What are the waiting periods?",
            "Explain room rent limits.",
            "What is covered under pre-hospitalization?",
          ].map((item) => (
            <button key={item} onClick={() => void submit(item)}>
              {item}
            </button>
          ))}
        </div>
      )}

      {loading && (
        <div className="panel loading-panel">
          <Loading text="Searching policy documents and preparing an answer..." />
        </div>
      )}

      {result && (
        <section className="panel answer-panel">
          <h3>{result.question}</h3>

          <div className="answer-text">{result.answer}</div>

          <div className="sources-heading">
            <FileText size={17} />
            Supporting sources
            <span>{result.sources?.length ?? 0}</span>
          </div>

          {result.sources?.length ? (
            result.sources.map((source, index) => (
              <div
                className="source-card"
                key={`${source.filename}-${source.page_number}-${index}`}
              >
                <div className="source-meta">
                  <strong>{source.product}</strong>
                  <span>Page {source.page_number}</span>
                </div>

                <div className="source-subtitle">
                  {source.insurer},{" "}
                  {source.document_type.replaceAll("_", " ")}
                </div>

                <p>{source.text}</p>

                <div className="source-file">{source.filename}</div>
              </div>
            ))
          ) : (
            <p className="muted-copy">
              No source passages were returned for this answer.
            </p>
          )}

          <div className="disclaimer-line">
            <ShieldCheck size={15} />
            Check the original policy wording and schedule before making a
            decision.
          </div>
        </section>
      )}
    </div>
  );
}


function ComparePlans({
  comparison,
  loading,
  onRefresh,
}: {
  comparison: ComparisonResponse | null;
  loading: boolean;
  onRefresh: () => void;
}) {
  const products = comparison?.products ?? [];

  const featureKeys = comparison?.compared_features?.length
    ? comparison.compared_features
    : [...new Set(products.flatMap((p) => Object.keys(p.features)))];

  return (
    <>
      <div className="page-intro intro-row">
        <div>
          <h2>Compare health plans.</h2>
          <p>
            Review the available verified policy features and their
            supporting evidence.
          </p>
        </div>

        <button className="secondary-button" onClick={onRefresh}>
          <RefreshCw size={15} /> Refresh data
        </button>
      </div>

      {loading ? (
        <div className="panel">
          <Loading />
        </div>
      ) : products.length === 0 ? (
        <div className="panel">
          <EmptyState text="No policy comparison data is available." />
        </div>
      ) : (
        <>
          <div className="comparison-summary">
            <div>
              <strong>{products.length}</strong>
              <span>Plans available</span>
            </div>

            <div>
              <strong>{featureKeys.length}</strong>
              <span>Feature categories</span>
            </div>

            <div>
              <strong>
                {products.reduce(
                  (n, p) => n + Object.values(p.features).flat().length,
                  0
                )}
              </strong>
              <span>Evidence records</span>
            </div>
          </div>

          <section className="panel comparison-panel">
            <div className="comparison-table-wrap">
              <table className="comparison-table">
                <thead>
                  <tr>
                    <th>Policy feature</th>

                    {products.map((p) => (
                      <th key={p.product_id}>
                        <strong>{p.product_name}</strong>
                        <span>{p.insurer}</span>
                      </th>
                    ))}
                  </tr>
                </thead>

                <tbody>
                  {featureKeys.map((key) => (
                    <tr key={key}>
                      <td className="feature-name">
                        {key.replaceAll("_", " ")}
                      </td>

                      {products.map((p) => {
                        const entries = p.features[key] ?? [];

                        return (
                          <td key={p.product_id}>
                            {entries.length ? (
                              entries.map((entry, i) => (
                                <div
                                  className="comparison-evidence"
                                  key={`${entry.source_chunk_id}-${i}`}
                                >
                                  <p>
                                    {entry.value_text ||
                                      entry.evidence_text ||
                                      "Evidence available"}
                                  </p>

                                  <span
                                    className={`applicability ${entry.applicability}`}
                                  >
                                    {entry.applicability.replaceAll(
                                      "_",
                                      " "
                                    )}
                                  </span>

                                  {entry.source_page && (
                                    <small>
                                      Page {entry.source_page}
                                    </small>
                                  )}
                                </div>
                              ))
                            ) : (
                              <span className="not-assessed">
                                Not assessed
                              </span>
                            )}
                          </td>
                        );
                      })}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          <p className="table-note">
            <CircleHelp size={15} />
            “Not assessed” means the database has no verified evidence for
            that feature. It does not mean the benefit is excluded.
          </p>

          {comparison?.disclaimer && (
            <p className="disclaimer-line">
              <ShieldCheck size={15} />
              {comparison.disclaimer}
            </p>
          )}
        </>
      )}
    </>
  );
}

function Recommendations() {
  const [sumInsured, setSumInsured] = useState("1000000");
  const [treatment, setTreatment] = useState("oral_chemotherapy");
  const [minimumLimit, setMinimumLimit] = useState("150000");
  const [includeOptional, setIncludeOptional] = useState(false);

  const [result, setResult] =
    useState<RecommendationResponse | null>(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const submit = async () => {
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await getRecommendations({
        sum_insured: sumInsured
          ? Number(sumInsured)
          : undefined,

        treatment_requirements: treatment.trim()
          ? [
              {
                treatment_key: treatment.trim(),
                minimum_limit: minimumLimit
                  ? Number(minimumLimit)
                  : undefined,
              },
            ]
          : [],

        preferred_features: [],
        include_optional_benefits: includeOptional,
      });

      setResult(response);
    } catch (err) {
      setError(
        getErrorMessage(
          err,
          "Unable to generate recommendations."
        )
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <div className="page-intro">
        <h2>What matters most to you?</h2>
        <p>
          Set your requirements to see how the available policy evidence
          matches them.
        </p>
      </div>

      <div className="recommend-layout">
        <section className="panel preference-panel">
          <div className="panel-heading">
            <div>
              <h3>Your requirements</h3>
              <p>Enter the criteria you want to evaluate.</p>
            </div>

            <SlidersHorizontal size={19} className="muted-icon" />
          </div>

          <label className="field-label" htmlFor="sum-insured">
            Desired sum insured
          </label>

          <select
            id="sum-insured"
            value={sumInsured}
            onChange={(e) => setSumInsured(e.target.value)}
          >
            <option value="500000">₹5 lakh</option>
            <option value="750000">₹7.5 lakh</option>
            <option value="1000000">₹10 lakh</option>
            <option value="1500000">₹15 lakh</option>
            <option value="2000000">₹20 lakh</option>
            <option value="2500000">₹25 lakh</option>
            <option value="5000000">₹50 lakh</option>
            <option value="10000000">₹1 crore</option>
          </select>

          <div className="field-divider" />

          <div className="field-label">
            Treatment requirement <span>Optional</span>
          </div>

          <input
            value={treatment}
            onChange={(e) => setTreatment(e.target.value)}
            placeholder="e.g. oral_chemotherapy"
          />

          <div className="field-hint">
            Use a treatment key present in the policy evidence, such as{" "}
            <code>oral_chemotherapy</code>.
          </div>

          <label className="field-label" htmlFor="minimum-limit">
            Minimum treatment limit (₹)
          </label>

          <input
            id="minimum-limit"
            type="number"
            min="1"
            value={minimumLimit}
            onChange={(e) => setMinimumLimit(e.target.value)}
          />

          <label className="toggle-row">
            <input
              type="checkbox"
              checked={includeOptional}
              onChange={(e) => setIncludeOptional(e.target.checked)}
            />

            <span>
              <strong>Include optional benefits</strong>
              <small>
                Consider benefits that require an optional add-on.
              </small>
            </span>
          </label>

          <button
            className="primary-button full-button"
            onClick={() => void submit()}
            disabled={loading}
          >
            {loading ? (
              <LoaderCircle className="spin" size={17} />
            ) : (
              <CheckCircle2 size={17} />
            )}
            Generate recommendations
          </button>

          {error && <div className="inline-error">{error}</div>}
        </section>

        <div className="recommend-info">
          <div className="info-icon">
            <ShieldCheck size={25} />
          </div>

          <h3>Transparent by design.</h3>

          <p>
            Recommendations are based on verified policy records and the
            criteria you enter.
          </p>

          <ul>
            <li>
              <CheckCircle2 size={16} /> Evidence-backed matches
            </li>
            <li>
              <CheckCircle2 size={16} /> Missing information shown clearly
            </li>
            <li>
              <CheckCircle2 size={16} /> Optional benefits identified separately
            </li>
          </ul>

          <div className="info-note">
            A score is an evidence-fit indicator, not a guarantee of
            coverage or a personalized insurance suitability assessment.
          </div>
        </div>
      </div>

      {loading && (
        <div className="panel loading-panel">
          <Loading text="Evaluating available policy evidence..." />
        </div>
      )}

      {result && (
        <section className="results-section">
          <div className="section-heading">
            <div>
              <h3>Recommendation results</h3>
              <p>
                Plans ranked using available evidence coverage and match
                scores.
              </p>
            </div>
          </div>

          {result.recommendations.map((item, index) => (
            <div className="panel result-card" key={item.product_id}>
              <div className="result-top">
                <div className="result-rank">#{index + 1}</div>

                <div className="result-title">
                  <h3>{item.product_name}</h3>
                  <span>
                    {item.assessed_criteria} of{" "}
                    {item.total_requested_criteria} criteria assessed
                  </span>
                </div>

                <div className="score-block">
                  <strong>{item.score.toFixed(0)}%</strong>
                  <span>Match score</span>
                </div>
              </div>

              <div className="score-track">
                <div style={{ width: `${item.score}%` }} />
              </div>

              <div className="result-metrics">
                <span>
                  Evidence coverage{" "}
                  <strong>
                    {item.evidence_coverage_pct.toFixed(0)}%
                  </strong>
                </span>

                <span>
                  Matched <strong>{item.matched_features.length}</strong>
                </span>

                <span>
                  Unassessed{" "}
                  <strong>{item.unassessed_criteria.length}</strong>
                </span>
              </div>

              {item.explanation.map((line, i) => (
                <p className="explanation-line" key={i}>
                  <CheckCircle2 size={15} /> {line}
                </p>
              ))}

              {item.unassessed_criteria.length > 0 && (
                <div className="unassessed-note">
                  <CircleHelp size={15} />
                  Not assessed: {item.unassessed_criteria.join(", ")}
                </div>
              )}

              {item.evidence.length > 0 && (
                <details className="evidence-details">
                  <summary>
                    View supporting evidence ({item.evidence.length})
                  </summary>

                  {item.evidence.map((ev, i) => (
                    <div
                      className="evidence-detail"
                      key={`${ev.feature_key}-${i}`}
                    >
                      <strong>{ev.feature_name || ev.feature_key}</strong>
                      <p>{ev.value_text || ev.evidence_text}</p>

                      {ev.source_page && (
                        <small>Policy page {ev.source_page}</small>
                      )}
                    </div>
                  ))}
                </details>
              )}
            </div>
          ))}

          <p className="disclaimer-line">
            <ShieldCheck size={15} /> {result.disclaimer}
          </p>
        </section>
      )}
    </>
  );
}

function Documents({
  documents,
  onRefresh,
  onError,
}: {
  documents: UploadedDocument[];
  onRefresh: () => void;
  onError: (message: string) => void;
}) {
  const [file, setFile] = useState<File | null>(null);
  const [insurer, setInsurer] = useState("care_health");
  const [product, setProduct] = useState("Care Supreme");
  const [documentType, setDocumentType] = useState("policy_wording");
  const [uploading, setUploading] = useState(false);
  const [success, setSuccess] = useState("");

  const submit = async () => {
    if (!file) {
      onError("Choose a PDF file before uploading.");
      return;
    }

    if (
      file.type !== "application/pdf" &&
      !file.name.toLowerCase().endsWith(".pdf")
    ) {
      onError("Only PDF documents are supported.");
      return;
    }

    setUploading(true);
    setSuccess("");
    onError("");

    try {
      const response = await uploadDocument(
        file,
        insurer,
        product,
        documentType
      );

      setSuccess(
        `${response.filename} was processed successfully. ${response.chunks_created} chunks created.`
      );

      setFile(null);

      const picker = document.getElementById(
        "pdf-file"
      ) as HTMLInputElement | null;

      if (picker) picker.value = "";

      onRefresh();
    } catch (err) {
      onError(
        getErrorMessage(
          err,
          "Upload failed. Check the file and backend connection."
        )
      );
    } finally {
      setUploading(false);
    }
  };

  return (
    <>
      <div className="page-intro">
        <h2>Your documents, in one place.</h2>
        <p>
          Upload policy PDFs to make their contents searchable by the AI
          assistant.
        </p>
      </div>

      <div className="documents-layout">
        <section className="panel upload-panel">
          <div className="panel-heading">
            <div>
              <h3>Upload a policy document</h3>
              <p>PDF files only.</p>
            </div>

            <UploadCloud size={21} className="muted-icon" />
          </div>

          <label className="upload-drop" htmlFor="pdf-file">
            <div className="upload-icon">
              <UploadCloud size={25} />
            </div>

            <strong>
              {file ? file.name : "Choose a PDF document"}
            </strong>

            <span>
              {file
                ? `${(file.size / 1024 / 1024).toFixed(2)} MB selected`
                : "Browse your computer to select a file"}
            </span>

            <span className="browse-label">Browse files</span>
          </label>

          <input
            id="pdf-file"
            className="hidden-input"
            type="file"
            accept="application/pdf,.pdf"
            onChange={(e) =>
              setFile(e.target.files?.[0] ?? null)
            }
          />

          <label className="field-label" htmlFor="doc-insurer">
            Insurance company
          </label>

          <select
            id="doc-insurer"
            value={insurer}
            onChange={(e) => setInsurer(e.target.value)}
          >
            <option value="care_health">Care Health</option>
            <option value="hdfc_ergo">HDFC ERGO</option>
            <option value="star_health">Star Health</option>
            <option value="niva_bupa">Niva Bupa</option>
            <option value="other">Other</option>
          </select>

          <label className="field-label" htmlFor="doc-product">
            Product name
          </label>

          <input
            id="doc-product"
            value={product}
            onChange={(e) => setProduct(e.target.value)}
            placeholder="Enter policy product name"
          />

          <label className="field-label" htmlFor="doc-type">
            Document type
          </label>

          <select
            id="doc-type"
            value={documentType}
            onChange={(e) => setDocumentType(e.target.value)}
          >
            <option value="policy_wording">Policy wording</option>
            <option value="customer_information_sheet">
              Customer information sheet
            </option>
            <option value="brochure">Brochure</option>
            <option value="other">Other</option>
          </select>

          <button
            className="primary-button full-button"
            disabled={!file || uploading || !product.trim()}
            onClick={() => void submit()}
          >
            {uploading ? (
              <LoaderCircle className="spin" size={17} />
            ) : (
              <Plus size={17} />
            )}
            Upload and process
          </button>

          {success && (
            <div className="success-message">
              <CheckCircle2 size={17} /> {success}
            </div>
          )}

          <p className="upload-footnote">
            <ShieldCheck size={14} />
            Documents are processed by your local InsureEase backend.
          </p>
        </section>

        <section className="panel document-list-panel">
          <div className="panel-heading">
            <div>
              <h3>Uploaded documents</h3>
              <p>
                {documents.length} document
                {documents.length === 1 ? "" : "s"} in your library
              </p>
            </div>

            <button className="icon-text-button" onClick={onRefresh}>
              <RefreshCw size={15} /> Refresh
            </button>
          </div>

          {documents.length === 0 ? (
            <EmptyState text="Your uploaded documents will appear here." />
          ) : (
            documents.map((doc) => (
              <div className="document-row" key={doc.upload_id}>
                <div className="document-icon">
                  <FileText size={20} />
                </div>

                <div className="document-details">
                  <strong>{doc.filename}</strong>
                  <span>
                    {doc.insurer}, {doc.product}
                  </span>
                  <small>
                    {doc.document_type.replaceAll("_", " ")},{" "}
                    {doc.chunk_count} chunks,{" "}
                    {formatDate(doc.uploaded_at)}
                  </small>
                </div>

                <span className="processed-tag">
                  <CheckCircle2 size={13} /> Processed
                </span>
              </div>
            ))
          )}
        </section>
      </div>
    </>
  );
}

function Loading({ text = "Loading data..." }: { text?: string }) {
  return (
    <div className="loading-state">
      <LoaderCircle className="spin" size={21} />
      <span>{text}</span>
    </div>
  );
}

function EmptyState({ text }: { text: string }) {
  return (
    <div className="empty-state">
      <FileText size={25} />
      <span>{text}</span>
    </div>
  );
}

export default App;