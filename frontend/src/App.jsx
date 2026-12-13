import { useState } from "react";
import "./App.css";

function App() {
  const [request, setRequest] = useState("");
  const [showResults, setShowResults] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [isDownloading, setIsDownloading] = useState(false);
  const [analysis, setAnalysis] = useState(null);
  const [brief, setBrief] = useState("");
  const [error, setError] = useState("");

  // Convert backend brief object into editable text
  const formatBrief = (data) => {
    const sections = [
      `Project: ${data.project_name || "Not specified"}`,
      "",
      "Features:",
      ...(data.features?.length
        ? data.features.map((item) => `- ${item}`)
        : ["- Not specified"]),
      "",
      "Deliverables:",
      ...(data.deliverables?.length
        ? data.deliverables.map((item) => `- ${item}`)
        : ["- Not specified"]),
      "",
      "Constraints:",
      ...(data.constraints?.length
        ? data.constraints.map((item) => `- ${item}`)
        : ["- None specified"]),
      "",
      "Dates:",
      ...(data.dates?.length
        ? data.dates.map((item) => `- ${item}`)
        : ["- Not specified"]),
      "",
      "Responsibilities:",
      ...(data.responsibilities?.length
        ? data.responsibilities.map((item) => `- ${item}`)
        : ["- Not specified"]),
      "",
      "Details to Confirm:",
      ...(data.unresolved_fields?.length
        ? data.unresolved_fields.map((item) => `- ${item}`)
        : ["- No unresolved fields identified."]),
    ];

    return sections.join("\n");
  };

  // Analyse Request using deployed FastAPI backend
  const analyseRequest = async () => {
    if (!request.trim()) {
      alert("Please enter a client request first.");
      return;
    }

    setIsLoading(true);
    setError("");

    try {
      const response = await fetch(
        "https://briefready-fz83.onrender.com/analyze",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            original_request: request,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to analyse the request."
        );
      }

      setAnalysis(data);
      setBrief(formatBrief(data.brief || {}));
      setShowResults(true);

      window.scrollTo({
        top: 0,
        behavior: "smooth",
      });

    } catch (err) {
      console.error("Analysis error:", err);

      setError(
        err.message ||
        "Unable to connect to the backend. Please check whether the server is running."
      );

    } finally {
      setIsLoading(false);
    }
  };

  // Copy Project Brief
  const copyBrief = async () => {
    try {
      await navigator.clipboard.writeText(brief);
      alert("Project brief copied!");
    } catch {
      alert("Unable to copy. Please select and copy the text manually.");
    }
  };

  // Download Project PDF
  const downloadPDF = async () => {
    if (!analysis) {
      alert("No analysis available to download.");
      return;
    }

    setIsDownloading(true);

    try {
      const response = await fetch(
        "https://briefready-fz83.onrender.com/analyze/pdf",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(analysis),
        }
      );

      if (!response.ok) {
        let message = "Unable to download PDF.";

        try {
          const data = await response.json();
          message = data.detail || message;
        } catch {
          // Keep default error message
        }

        throw new Error(message);
      }

      const blob = await response.blob();

      const url = window.URL.createObjectURL(blob);

      const link = document.createElement("a");
      link.href = url;
      link.download = "BriefReady_Project_Brief.pdf";

      document.body.appendChild(link);
      link.click();

      link.remove();
      window.URL.revokeObjectURL(url);

    } catch (err) {
      console.error("PDF download error:", err);
      alert(
        err.message ||
        "Unable to download the PDF. Please try again."
      );
    } finally {
      setIsDownloading(false);
    }
  };

  // Return to input view without deleting the previous analysis
  const resetAnalysis = () => {
    setShowResults(false);
    setError("");

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  };

  // Get requirements based on backend status
  const requirements = analysis?.requirements || [];

  const confirmed = requirements.filter(
    (item) => item.status === "Confirmed"
  );

  const unclear = requirements.filter(
    (item) => item.status === "Unclear"
  );

  const missing = requirements.filter(
    (item) => item.status === "Missing"
  );

  // Project Completeness Score
  const totalRequirements = requirements.length;

  const completenessScore =
    totalRequirements > 0
      ? Math.round((confirmed.length / totalRequirements) * 100)
      : 0;

  const vagueTerms = analysis?.vague_terms || [];
  const questions = analysis?.client_questions || [];
  const deliverables = analysis?.brief?.deliverables || [];

  // Display requirement descriptions
  const renderRequirements = (items, emptyMessage) => {
    if (!items.length) {
      return (
        <div className="result-item">
          {emptyMessage}
        </div>
      );
    }

    return items.map((item, index) => (
      <div className="result-item" key={index}>
        <span>•</span> {item.description}
      </div>
    ));
  };

  return (
    <div className="app">

      {/* Navigation */}
      <nav className="navbar">
        <div className="logo">
          Brief<span>Ready</span>.
        </div>

        {!showResults ? (
          <div className="nav-links">
            <a href="#analyser" className="nav-button">
              Get Started
            </a>
          </div>
        ) : (
          <div className="nav-links">
            <button
              className="secondary-button"
              onClick={resetAnalysis}
            >
              ← Back to Request
            </button>
          </div>
        )}
      </nav>

      {/* INPUT PAGE */}
      {!showResults && (
        <>
          {/* Hero Section */}
          <section className="hero" id="how-it-works">

            <div className="hero-badge">
              ✦ AI-Powered Project Clarity
            </div>

            <h1>
              From vague ideas to
              <span> clear project briefs.</span>
            </h1>

            <p className="hero-description">
              Stop guessing what your clients really want.
              Turn incomplete project requests into clear,
              structured and actionable briefs with AI.
            </p>

            {/* Request Input */}
            <div className="request-card" id="analyser">

              <div className="input-heading">
                <h2>Let's understand your project</h2>
                <p>
                  Paste your client's request below to get started.
                </p>
              </div>

              <textarea
                placeholder="Example: I want a modern shopping website with payment options. Make it attractive and complete it quickly..."
                value={request}
                onChange={(e) => setRequest(e.target.value)}
              />

              <div className="input-footer">
                <span>{request.length} characters</span>

                <button
                  onClick={analyseRequest}
                  disabled={isLoading}
                >
                  {isLoading
                    ? "Analysing Request..."
                    : "Analyse Request →"}
                </button>
              </div>

              {error && (
                <p role="alert" className="error-message">
                  {error}
                </p>
              )}

            </div>
          </section>
        </>
      )}

      {/* RESULTS PAGE */}
      {showResults && analysis && (
        <section className="results-section" id="results">

          <div className="results-heading">
            <div>
              <span className="results-badge">
                ✦ Analysis Complete
              </span>

              <h2>Your Project Analysis</h2>

              <p>
                Here's what we understood from your client's request.
              </p>
            </div>

            <button
              className="secondary-button"
              onClick={resetAnalysis}
            >
              ← Edit Request
            </button>
          </div>

          {/* Original Request */}
          <div className="original-request">
            <h3>Original Client Request</h3>
            <p>"{analysis.original_request}"</p>
          </div>

          {/* Project Completeness Score */}
          <div className="completeness-card">

            <div className="completeness-header">
              <div>
                <h3>Project Completeness</h3>
                <p>
                  How clearly are the project requirements defined?
                </p>
              </div>

              <span className="completeness-percentage">
                {completenessScore}%
              </span>
            </div>

            <div className="progress-background">
              <div
                className="progress-fill"
                style={{
                  width: `${completenessScore}%`
                }}
              ></div>
            </div>

            <p className="completeness-count">
              {confirmed.length} confirmed out of{" "}
              {totalRequirements} requirements
            </p>

            <div className="completeness-list">

              <div className="completeness-item">
                <span>Confirmed Requirements</span>
                <span className="status provided">
                  {confirmed.length}
                </span>
              </div>

              <div className="completeness-item">
                <span>Unclear Requirements</span>
                <span className="status unclear">
                  {unclear.length}
                </span>
              </div>

              <div className="completeness-item">
                <span>Missing Requirements</span>
                <span className="status missing">
                  {missing.length}
                </span>
              </div>

            </div>
          </div>

          {/* Requirement Cards */}
          <div className="analysis-grid">

            <div className="analysis-card confirmed-card">
              <h3>✓ Confirmed Requirements</h3>
              <p className="card-description">
                Information clearly stated by the client.
              </p>

              {renderRequirements(
                confirmed,
                "No confirmed requirements identified."
              )}
            </div>

            <div className="analysis-card unclear-card">
              <h3>! Unclear Requirements</h3>
              <p className="card-description">
                Details that need clarification.
              </p>

              {renderRequirements(
                unclear,
                "No unclear requirements identified."
              )}
            </div>

            <div className="analysis-card missing-card">
              <h3>＋ Missing Information</h3>
              <p className="card-description">
                Information not provided by the client.
              </p>

              {renderRequirements(
                missing,
                "No missing requirements identified."
              )}
            </div>

            {/* Vague Words */}
            <div className="analysis-card vague-card">
              <h3>◇ Vague Words Detected</h3>

              <p className="card-description">
                Words that could have multiple meanings.
              </p>

              <div className="vague-tags">
                {vagueTerms.length > 0 ? (
                  vagueTerms.map((item, index) => (
                    <span
                      key={index}
                      title={item.explanation}
                    >
                      {item.term}
                    </span>
                  ))
                ) : (
                  <span>No vague words detected</span>
                )}
              </div>

              {vagueTerms.map((item, index) => (
                <div className="result-item" key={index}>
                  {item.explanation}
                </div>
              ))}
            </div>

          </div>

          {/* Clarification Questions */}
          <div className="detail-card">
            <h3>Questions to Ask Your Client</h3>

            <p className="card-description">
              Resolve these questions before starting development.
            </p>

            {questions.length > 0 ? (
              questions.map((item, index) => (
                <div className="question-item" key={index}>
                  <span>{index + 1}</span>

                  <div className="question-content">
                    <p>{item.question}</p>

                    <small className="question-priority">
                      Priority: {item.priority}
                    </small>
                  </div>
                </div>
              ))
            ) : (
              <p>No clarification questions generated.</p>
            )}
          </div>

          {/* Suggested Deliverables */}
          <div className="detail-card">
            <h3>Suggested Deliverables</h3>

            <p className="card-description">
              A preliminary checklist to discuss with the client.
            </p>

            {deliverables.length > 0 ? (
              deliverables.map((item, index) => (
                <div
                  className="deliverable-item"
                  key={index}
                >
                  <span>✓</span>
                  {item}
                </div>
              ))
            ) : (
              <p>No deliverables identified.</p>
            )}
          </div>

          {/* Editable Project Brief */}
          <div className="brief-card">

            <div className="brief-header">

              <div>
                <h3>Generated Project Brief</h3>

                <p className="card-description">
                  Review and edit your brief before sharing it.
                </p>
              </div>

              <div className="brief-actions">

                <button
                  onClick={copyBrief}
                  className="copy-button"
                >
                  Copy Brief
                </button>

                <button
                  onClick={downloadPDF}
                  className="pdf-button"
                  disabled={isDownloading}
                >
                  {isDownloading
                    ? "Preparing PDF..."
                    : "📄 Download PDF"}
                </button>

              </div>

            </div>

            <textarea
              className="brief-editor"
              value={brief}
              onChange={(e) => setBrief(e.target.value)}
            />

          </div>

          <p className="sample-note">
            Analysis generated using the BriefReady backend.
            Review all details with the client before development.
          </p>

        </section>
      )}

      {/* Footer */}
      <footer>
        <div className="logo">
          Brief<span>Ready</span>.
        </div>

        <p>Less guessing. More building.</p>
      </footer>

    </div>
  );
}

export default App;