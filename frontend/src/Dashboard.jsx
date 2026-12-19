
import { useEffect, useState } from "react";
import "./Dashboard.css";

const API_URL = "https://briefready-fz83.onrender.com";

function Dashboard({ token, user, onNewProject, onOpenProject, onLogout }) {
  const [projects, setProjects] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadProjects = async () => {
      try {
        setIsLoading(true);
        setError("");

        const response = await fetch(`${API_URL}/projects`, {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });

        const data = await response.json();

        if (!response.ok) {
          throw new Error(data.detail || "Unable to load projects.");
        }

        setProjects(data.projects || []);
      } catch (err) {
        setError(err.message);
      } finally {
        setIsLoading(false);
      }
    };

    if (token) {
      loadProjects();
    }
  }, [token]);

  const activeProjects = projects.filter(
    (project) => !project.is_archived
  );

  const archivedProjects = projects.filter(
    (project) => project.is_archived
  );

  const readyProjects = activeProjects.filter(
    (project) => project.readiness_status === "Ready"
  );

  const needsAttention = activeProjects.filter(
    (project) => project.readiness_status !== "Ready"
  );

  const averageScore = activeProjects.length
    ? Math.round(
        activeProjects.reduce(
          (total, project) =>
            total + (project.completeness_score || 0),
          0
        ) / activeProjects.length
      )
    : 0;

  return (
    <div className="dashboard-page">
      <header className="dashboard-navbar">
        <div className="dashboard-logo">
          Brief<span>Ready</span>.
        </div>

        <div className="dashboard-nav-right">
          <span>Welcome, {user?.name || "User"}</span>
          <button onClick={onLogout}>Logout</button>
        </div>
      </header>

      <main className="dashboard-main">
        <section className="dashboard-heading">
          <div>
            <p className="dashboard-eyebrow">WORKSPACE</p>
            <h1>Your Projects</h1>
            <p>
              Track your projects, review requirements, and turn
              client ideas into clear project briefs.
            </p>
          </div>

          <button
            className="dashboard-create-button"
            onClick={onNewProject}
          >
            + New Project
          </button>
        </section>

        <section className="dashboard-stats">
          <div className="dashboard-stat-card">
            <span>Total Projects</span>
            <strong>{activeProjects.length}</strong>
          </div>

          <div className="dashboard-stat-card">
            <span>Ready Projects</span>
            <strong>{readyProjects.length}</strong>
          </div>

          <div className="dashboard-stat-card">
            <span>Needs Attention</span>
            <strong>{needsAttention.length}</strong>
          </div>

          <div className="dashboard-stat-card">
            <span>Average Completeness</span>
            <strong>{averageScore}%</strong>
          </div>
        </section>

        <section className="dashboard-project-section">
          <div className="dashboard-section-heading">
            <div>
              <h2>Recent Projects</h2>
              <p>Your saved project workspace.</p>
            </div>
            <span>{activeProjects.length} projects</span>
          </div>

          {isLoading ? (
            <div className="dashboard-message">
              Loading your projects...
            </div>
          ) : error ? (
            <div className="dashboard-message dashboard-error">
              {error}
            </div>
          ) : activeProjects.length === 0 ? (
            <div className="dashboard-empty">
              <div className="dashboard-empty-icon">＋</div>
              <h3>No projects yet</h3>
              <p>
                Create your first project to start analysing
                client requirements.
              </p>
              <button
                className="dashboard-create-button"
                onClick={onNewProject}
              >
                Create Your First Project
              </button>
            </div>
          ) : (
            <div className="dashboard-project-grid">
              {activeProjects.map((project) => (
                <article
                  className="dashboard-project-card"
                  key={project.project_id}
                >
                  <div className="dashboard-project-top">
                    <span className="dashboard-project-label">
                      PROJECT
                    </span>
                    <span
                      className={`dashboard-status ${
                        project.readiness_status === "Ready"
                          ? "status-ready"
                          : "status-pending"
                      }`}
                    >
                      {project.readiness_status || "Not Analysed"}
                    </span>
                  </div>

                  <h3>{project.name}</h3>

                  <p className="dashboard-project-description">
                    {project.description ||
                      "No project description added."}
                  </p>

                  <div className="dashboard-score">
                    <div>
                      <span>Completeness</span>
                      <strong>
                        {project.completeness_score ?? 0}%
                      </strong>
                    </div>
                    <div className="dashboard-score-track">
                      <div
                        style={{
                          width: `${Math.min(
                            100,
                            Math.max(
                              0,
                              project.completeness_score || 0
                            )
                          )}%`,
                        }}
                      />
                    </div>
                  </div>

                  <div className="dashboard-project-footer">
                    <span>
                      {project.created_at
                        ? new Date(
                            project.created_at
                          ).toLocaleDateString()
                        : ""}
                    </span>

                    <button
                      onClick={() => onOpenProject(project)}
                    >
                      Open Project →
                    </button>
                  </div>
                </article>
              ))}
            </div>
          )}

          {!isLoading && archivedProjects.length > 0 && (
            <p className="dashboard-archived-note">
              {archivedProjects.length} archived projects are hidden
              from this view.
            </p>
          )}
        </section>
      </main>

      <footer className="dashboard-footer">
        BriefReady · Less guessing. More building.
      </footer>
    </div>
  );
}

export default Dashboard;
