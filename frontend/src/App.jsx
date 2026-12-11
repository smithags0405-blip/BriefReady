
import { useState } from "react";
import "./App.css";

function App() {
  const [request, setRequest] = useState("");
  const [showResults, setShowResults] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  const [brief, setBrief] = useState(
    "Project: E-commerce Shopping Website\n\nObjective: Build a modern shopping website that allows customers to browse products and make purchases online.\n\nConfirmed Requirements:\n- Shopping website\n- Payment options\n\nDetails to Confirm:\n- Required pages and features\n- Supported payment methods\n- Project deadline\n\nNote: These details must be confirmed with the client before development."
  );

  // Analyse Request
  const analyseRequest = () => {
    if (!request.trim()) {
      alert("Please enter a client request first.");
      return;
    }

    setIsLoading(true);

    // Temporary demo loading state
    setTimeout(() => {
      setIsLoading(false);
      setShowResults(true);

      setTimeout(() => {
        document.getElementById("results")?.scrollIntoView({
          behavior: "smooth"
        });
      }, 100);

    }, 800);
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

  // Edit Request
  const resetAnalysis = () => {
    setShowResults(false);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  // Sample Analysis Data
  const confirmed = [
    "An e-commerce shopping website is required.",
    "The website should support payment options."
  ];

  const unclear = [
    "The word 'modern' does not define a specific design style.",
    "The word 'attractive' is subjective and needs clarification.",
    "The meaning of 'complete it quickly' is not specific."
  ];

  const missing = [
    "Target audience and type of products.",
    "Required website pages and features.",
    "Specific payment methods.",
    "Expected project deadline and budget."
  ];

  const questions = [
    "Who is the target audience for the shopping website?",
    "Which pages are required, such as Home, Products, Cart and Checkout?",
    "Which payment methods should be supported?",
    "Do you have any preferred website designs or examples?",
    "What is the exact project deadline?"
  ];

  const deliverables = [
    "E-commerce website",
    "Product browsing interface",
    "Shopping cart and checkout",
    "Payment integration (method to be confirmed)"
  ];

  return (
    <div className="app">

      {/* Navigation */}
      <nav className="navbar">
        <div className="logo">
          Brief<span>Ready</span>.
        </div>

        <div className="nav-links">
          <a href="#how-it-works">How it works</a>
          <a href="#features">Features</a>
          <a href="#analyser" className="nav-button">
            Get Started
          </a>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="hero">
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
            <p>Paste your client's request below to get started.</p>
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
              {isLoading ? "Preparing Preview..." : "Analyse Request →"}
            </button>
          </div>
        </div>
      </section>

      {/* Analysis Results */}
      {showResults && (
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
            <p>"{request}"</p>
          </div>

          {/* Requirement Cards */}
          <div className="analysis-grid">

            {/* Confirmed Requirements */}
            <div className="analysis-card confirmed-card">
              <h3>✓ Confirmed Requirements</h3>

              <p className="card-description">
                Information clearly stated by the client.
              </p>

              {confirmed.map((item, index) => (
                <div className="result-item" key={index}>
                  <span>✓</span> {item}
                </div>
              ))}
            </div>

            {/* Unclear Requirements */}
            <div className="analysis-card unclear-card">
              <h3>! Unclear Requirements</h3>

              <p className="card-description">
                Details that need clarification.
              </p>

              {unclear.map((item, index) => (
                <div className="result-item" key={index}>
                  <span>!</span> {item}
                </div>
              ))}
            </div>

            {/* Missing Information */}
            <div className="analysis-card missing-card">
              <h3>＋ Missing Information</h3>

              <p className="card-description">
                Information not provided by the client.
              </p>

              {missing.map((item, index) => (
                <div className="result-item" key={index}>
                  <span>•</span> {item}
                </div>
              ))}
            </div>

            {/* Vague Words */}
            <div className="analysis-card vague-card">
              <h3>◇ Vague Words Detected</h3>

              <p className="card-description">
                Words that could have multiple meanings.
              </p>

              <div className="vague-tags">
                <span>Modern</span>
                <span>Attractive</span>
                <span>Quickly</span>
              </div>
            </div>

          </div>

          {/* Clarification Questions */}
          <div className="detail-card">
            <h3>Questions to Ask Your Client</h3>

            <p className="card-description">
              Resolve these questions before starting development.
            </p>

            {questions.map((item, index) => (
              <div className="question-item" key={index}>
                <span>{index + 1}</span>
                {item}
              </div>
            ))}
          </div>

          {/* Suggested Deliverables */}
          <div className="detail-card">
            <h3>Suggested Deliverables</h3>

            <p className="card-description">
              A preliminary checklist to discuss with the client.
            </p>

            {deliverables.map((item, index) => (
              <div className="deliverable-item" key={index}>
                <span>✓</span>
                {item}
              </div>
            ))}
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
            Demo mode: These are illustrative sample results, not live AI analysis.
          </p>

        </section>
      )}

      {/* Features Section */}
      <section className="features" id="features">
        <div className="section-heading">
          <h2>Clarity at every step</h2>
          <p>
            Everything you need to turn confusion into confidence.
          </p>
        </div>

        <div className="feature-grid">

          <div className="feature-card">
            <div className="feature-icon blue">✓</div>

            <h3>Identify Requirements</h3>

            <p>
              Separate confirmed requirements from unclear
              and missing information.
            </p>
          </div>

          <div className="feature-card">
            <div className="feature-icon purple">?</div>

            <h3>Ask Better Questions</h3>

            <p>
              Generate relevant clarification questions
              before development begins.
            </p>
          </div>

          <div className="feature-card">
            <div className="feature-icon green">▤</div>

            <h3>Create Clear Briefs</h3>

            <p>
              Transform client requests into structured
              and actionable project briefs.
            </p>
          </div>

        </div>
      </section>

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
