
import { useState } from "react";
import "./App.css";
import Auth from "./Auth";
import Dashboard from "./Dashboard";

const API_URL = "https://briefready-fz83.onrender.com";

function App() {
  const [token, setToken] = useState(
    () => localStorage.getItem("briefready_token")
  );

  const [user, setUser] = useState(() => {
    const savedUser = localStorage.getItem("briefready_user");
    return savedUser ? JSON.parse(savedUser) : null;
  });

  const [showDashboard, setShowDashboard] = useState(true);

  const [request, setRequest] = useState("");
  const [projectName, setProjectName] = useState("");
  const [projectDescription, setProjectDescription] = useState("");
  const [showResults, setShowResults] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [isDownloading, setIsDownloading] = useState(false);
  const [analysis, setAnalysis] = useState(null);
  const [brief, setBrief] = useState("");
  const [error, setError] = useState("");

  const [requestId, setRequestId] = useState(null);
  const [versionNumber, setVersionNumber] = useState(null);
  const [versions, setVersions] = useState([]);
  const [versionError, setVersionError] = useState("");
  const [isLoadingVersions, setIsLoadingVersions] = useState(false);

  const handleAuthSuccess = (data) => {
    localStorage.setItem("briefready_token", data.access_token);
    localStorage.setItem("briefready_user", JSON.stringify(data.user));

    setToken(data.access_token);
    setUser(data.user);
    setShowDashboard(true);
  };

  const handleLogout = () => {
    localStorage.removeItem("briefready_token");
    localStorage.removeItem("briefready_user");

    setToken(null);
    setUser(null);
    setShowResults(false);
    setRequest("");
    setAnalysis(null);
    setBrief("");
    setRequestId(null);
    setVersionNumber(null);
    setVersions([]);
    setShowDashboard(true);
  };

  const formatBrief = (data) => {
    const sections = [
      `Project: ${data.project_name || "Not specified"}`,
      "",
      "Features:",
      ...(data.features?.length
        ? data.features.map(item => `- ${item}`)
        : ["- Not specified"]),
      "",
      "Deliverables:",
      ...(data.deliverables?.length
        ? data.deliverables.map(item => `- ${item}`)
        : ["- Not specified"]),
      "",
      "Constraints:",
      ...(data.constraints?.length
        ? data.constraints.map(item => `- ${item}`)
        : ["- None specified"]),
      "",
      "Dates:",
      ...(data.dates?.length
        ? data.dates.map(item => `- ${item}`)
        : ["- Not specified"]),
      "",
      "Responsibilities:",
      ...(data.responsibilities?.length
        ? data.responsibilities.map(item => `- ${item}`)
        : ["- Not specified"]),
      "",
      "Details to Confirm:",
      ...(data.unresolved_fields?.length
        ? data.unresolved_fields.map(item => `- ${item}`)
        : ["- No unresolved fields identified."]),
    ];

    return sections.join("\n");
  };

  const loadVersions = async (id) => {
    if (!id) return;

    setIsLoadingVersions(true);
    setVersionError("");

    try {
      const response = await fetch(
        `${API_URL}/requests/${id}/versions`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Could not load version history."
        );
      }

      setVersions(data.versions || []);
    } catch (err) {
      console.error("Version history error:", err);
      setVersionError(err.message);
    } finally {
      setIsLoadingVersions(false);
    }
  };

  const analyseRequest = async () => {
    if (!request.trim()) {
      alert("Please enter a client request first.");
      return;
    }

    setIsLoading(true);
    setError("");

    try {
      const payload = {
        project_name: projectName.trim(),
        project_description: projectDescription.trim() || null,
        original_request: request.trim(),
      };

      if (requestId !== null) {
        payload.request_id = requestId;
      }

      const response = await fetch(`${API_URL}/analyze`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(payload),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to analyse the request."
        );
      }

      setAnalysis(data);
      setBrief(formatBrief(data.brief || {}));

      if (data.saved && data.request_id) {
        setRequestId(data.request_id);
        setVersionNumber(data.version_number || null);
        await loadVersions(data.request_id);
      } else {
        setVersionError("");
        setVersions([]);
      }

      setShowResults(true);

      window.scrollTo({
        top: 0,
        behavior: "smooth",
      });
    } catch (err) {
      console.error("Analysis error:", err);
      setError(err.message || "Unable to connect to the backend.");
    } finally {
      setIsLoading(false);
    }
  };

  const createProject = async () => {
    if (!projectName.trim()) {
      setError("Please enter a project name.");
      return;
    }

    if (projectName.trim().length < 2) {
      setError("Project name must contain at least 2 characters.");
      return;
    }

    if (!request.trim() || request.trim().length < 10) {
      setError(
        "Please enter at least 10 characters of client requirements."
      );
      return;
    }

    await analyseRequest();
  };

  const viewVersion = async (version) => {
    if (!requestId) return;

    try {
      const response = await fetch(
        `${API_URL}/requests/${requestId}/versions/${version}`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Could not load this version."
        );
      }

      setAnalysis({
        ...data,
        saved: true,
        save_status: "saved",
        save_message: "Analysis saved successfully.",
      });

      setBrief(formatBrief(data.brief || {}));
      setVersionNumber(data.version_number || version);
      setRequest(data.original_request || request);
      setError("");

      window.scrollTo({
        top: 0,
        behavior: "smooth",
      });
    } catch (err) {
      alert(err.message);
    }
  };

  const downloadPDF = async (version = null) => {
    if (!requestId) {
      alert("PDF download requires a saved analysis.");
      return;
    }

    setIsDownloading(true);

    try {
      const endpoint = version
        ? `${API_URL}/requests/${requestId}/versions/${version}/pdf`
        : `${API_URL}/requests/${requestId}/pdf`;

      const response = await fetch(endpoint, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      if (!response.ok) {
        const data = await response.json().catch(() => ({}));

        throw new Error(
          data.detail || "PDF download failed."
        );
      }

      const pdfBlob = await response.blob();
      const downloadUrl = window.URL.createObjectURL(pdfBlob);

      const link = document.createElement("a");
      link.href = downloadUrl;
      link.download = version
        ? `BriefReady_Request_${requestId}_Version_${version}.pdf`
        : `BriefReady_Request_${requestId}_Latest.pdf`;

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.URL.revokeObjectURL(downloadUrl);
    } catch (err) {
      alert(err.message);
    } finally {
      setIsDownloading(false);
    }
  };

  const copyBrief = async () => {
    try {
      await navigator.clipboard.writeText(brief);
      alert("Project brief copied!");
    } catch {
      alert("Unable to copy. Please copy the text manually.");
    }
  };

  const resetAnalysis = () => {
    setShowResults(false);
    setError("");

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  };

  const startNewProject = () => {
    setProjectName("");
    setProjectDescription("");
    setRequest("");
    setRequestId(null);
    setVersionNumber(null);
    setVersions([]);
    setAnalysis(null);
    setBrief("");
    setError("");
    setVersionError("");
    setShowResults(false);
  };

  const requirements = analysis?.requirements || [];

  const confirmed = requirements.filter(
    item => item.status === "Confirmed"
  );

  const unclear = requirements.filter(
    item => item.status === "Unclear"
  );

  const missing = requirements.filter(
    item => item.status === "Missing"
  );

  const totalRequirements = requirements.length;

  const completenessScore =
    analysis?.completeness_score ??
    (totalRequirements > 0
      ? Math.round(
          (confirmed.length / totalRequirements) * 100
        )
      : 0);

  const vagueTerms = analysis?.vague_terms || [];
  const questions = analysis?.client_questions || [];
  const deliverables = analysis?.brief?.deliverables || [];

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

  if (!token) {
    return <Auth onAuthSuccess={handleAuthSuccess} />;
  }

  if (showDashboard) {
    return (
      <Dashboard
        token={token}
        user={user}
        onNewProject={() => {
          startNewProject();
          setShowDashboard(false);
        }}
        onOpenProject={async (project) => {
          setIsLoading(true);
          setError("");
          setVersionError("");
          setAnalysis(null);
          setBrief("");
          setVersions([]);

          setProjectName(project.name || "");
          setProjectDescription(project.description || "");
          setRequest(project.original_request || "");
          setRequestId(project.request_id || null);
          setVersionNumber(null);

          setShowDashboard(false);
          setShowResults(false);

          try {
            if (!project.request_id) {
              throw new Error(
                "No saved request ID found for this project."
              );
            }

            const response = await fetch(
              `${API_URL}/requests/${project.request_id}/latest`,
              {
                headers: {
                  Authorization: `Bearer ${token}`,
                },
              }
            );

            const data = await response.json();

            if (!response.ok) {
              throw new Error(
                typeof data.detail === "string"
                  ? data.detail
                  : "Could not load this project's analysis."
              );
            }

            setAnalysis({
              ...data,
              saved: true,
              save_status: "saved",
              save_message: "Analysis saved successfully.",
            });

            setBrief(formatBrief(data.brief || {}));
            setVersionNumber(data.version_number || null);

            await loadVersions(project.request_id);

            setShowResults(true);
          } catch (err) {
            console.error("Open project error:", err);
            setError(
              err.message || "Could not open this project."
            );
          } finally {
            setIsLoading(false);
          }
        }}
        onLogout={handleLogout}
      />
    );
  }

  return (
    <div className="app">

      <nav className="navbar">
        <div className="logo">
          Brief<span>Ready</span>.
        </div>

        <div className="nav-links">
          {user && (
            <span className="welcome-user">
              Welcome, {user.name}
            </span>
          )}

          <button
            className="secondary-button"
            onClick={() => {
              setShowDashboard(true);
              setShowResults(false);
            }}
          >
            Dashboard
          </button>

          {!showResults ? (
            <a href="#analyser" className="nav-button">
              Get Started
            </a>
          ) : (
            <button
              className="secondary-button"
              onClick={resetAnalysis}
            >
              ← Back to Request
            </button>
          )}

          <button
            className="secondary-button"
            onClick={handleLogout}
          >
            Logout
          </button>
        </div>
      </nav>

      {!showResults && (
        <>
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

            <div className="request-card" id="analyser">
              <div className="input-heading">
                <h2>Let's understand your project</h2>
                <p>
                  Paste your client's request below to get started.
                </p>
              </div>

              <div className="project-input-fields">
                <input
                  type="text"
                  placeholder="Enter project name"
                  value={projectName}
                  onChange={(e) => setProjectName(e.target.value)}
                />

                <textarea
                  className="project-description-input"
                  placeholder="Project description (optional)"
                  value={projectDescription}
                  onChange={(e) =>
                    setProjectDescription(e.target.value)
                  }
                  rows={2}
                />
              </div>

              {requestId && (
                <p className="version-info">
                  Continuing Request #{requestId}
                  {versionNumber
                    ? ` · Current Version ${versionNumber}`
                    : ""}
                </p>
              )}

              <textarea
                placeholder="Example: I want a modern shopping website with payment options. Make it attractive and complete it quickly..."
                value={request}
                onChange={(e) => setRequest(e.target.value)}
              />

              <div className="input-footer">
                <span>{request.length} characters</span>

                <button
                  onClick={createProject}
                  disabled={isLoading}
                >
                  {isLoading
                    ? "Analysing Request..."
                    : requestId
                      ? "Create New Version →"
                      : "Analyse Request →"}
                </button>
              </div>

              {error && (
                <p role="alert" className="error-message">
                  {error}
                </p>
              )}

              {requestId && (
                <button
                  className="new-project-button"
                  onClick={startNewProject}
                >
                  Start a completely new project
                </button>
              )}
            </div>
          </section>
        </>
      )}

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

         {/* Save status messages hidden */}

          <div className="detail-card version-card">
            <div className="version-header">
              <div>
                <h3>Analysis Version History</h3>
                <p className="card-description">
                  View earlier analyses of this project.
                </p>
              </div>

              {requestId && (
                <span className="request-id">
                  Request #{requestId}
                </span>
              )}
            </div>

            {!requestId ? (
              <p>
                Version history is available after the analysis is saved.
              </p>
            ) : isLoadingVersions ? (
              <p>Loading version history...</p>
            ) : versionError ? (
              <p className="error-message">{versionError}</p>
            ) : versions.length > 0 ? (
              <div className="version-list">
                {versions.map(item => (
                  <div
                    className="version-row"
                    key={item.version_number}
                  >
                    <div>
                      <strong>
                        Version {item.version_number}
                      </strong>

                      <small>
                        {item.created_at
                          ? new Date(
                              item.created_at
                            ).toLocaleString()
                          : ""}
                      </small>
                    </div>

                    <div className="version-actions">
                      <button
                        className="version-button"
                        disabled={
                          versionNumber === item.version_number
                        }
                        onClick={() =>
                          viewVersion(item.version_number)
                        }
                      >
                        {versionNumber === item.version_number
                          ? "Viewing"
                          : "View"}
                      </button>

                      <button
                        className="version-button"
                        onClick={() =>
                          downloadPDF(item.version_number)
                        }
                        disabled={isDownloading}
                      >
                        PDF
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p>No saved versions found.</p>
            )}
          </div>

          <div className="pdf-toolbar">
            <div>
              <strong>Export your analysis</strong>
              <p>
                Download the latest saved analysis as a PDF.
              </p>
            </div>

            <button
              onClick={() => downloadPDF()}
              disabled={!requestId || isDownloading}
            >
              {isDownloading
                ? "Preparing PDF..."
                : "↓ Download Latest PDF"}
            </button>
          </div>

          <div className="original-request">
            <h3>Original Client Request</h3>
            <p>
              "{analysis.original_request || request}"
            </p>
          </div>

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
                style={{ width: `${completenessScore}%` }}
              />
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
                <span>Missing Information</span>
                <span className="status missing">
                  {missing.length}
                </span>
              </div>
            </div>
          </div>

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

            <div className="analysis-card vague-card">
              <h3>◇ Vague Words Detected</h3>
              <p className="card-description">
                Words that could have multiple meanings.
              </p>

              <div className="vague-tags">
                {vagueTerms.length > 0
                  ? vagueTerms.map((item, index) => (
                      <span
                        key={index}
                        title={item.explanation}
                      >
                        {item.term}
                      </span>
                    ))
                  : <span>No vague words detected</span>}
              </div>

              {vagueTerms.map((item, index) => (
                <div className="result-item" key={index}>
                  {item.explanation}
                </div>
              ))}
            </div>
          </div>

          <div className="detail-card">
            <h3>Questions to Ask Your Client</h3>

            <p className="card-description">
              Resolve these questions before starting development.
            </p>

            {questions.length > 0
              ? questions.map((item, index) => (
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
              : <p>No clarification questions generated.</p>}
          </div>

          <div className="detail-card">
            <h3>Suggested Deliverables</h3>

            <p className="card-description">
              A preliminary checklist to discuss with the client.
            </p>

            {deliverables.length > 0
              ? deliverables.map((item, index) => (
                  <div className="deliverable-item" key={index}>
                    <span>✓</span>
                    {item}
                  </div>
                ))
              : <p>No deliverables identified.</p>}
          </div>

          <div className="brief-card">
            <div className="brief-header">
              <div>
                <h3>Generated Project Brief</h3>

                <p className="card-description">
                  Review and edit your brief before sharing it.
                </p>
              </div>

              <button onClick={copyBrief}>
                Copy Brief
              </button>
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
