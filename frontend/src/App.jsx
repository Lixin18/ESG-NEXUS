
import { useState, useEffect } from "react";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer
} from "recharts";
import "./App.css";

import {
  getOrganizations,
  getAssessments,
  getDocuments,
  getESGAnalysis,
  uploadDocument
} from "./api";

function App() {
  const [activePage, setActivePage] = useState("Overview");
  const [organizations, setOrganizations] = useState([]);
  const [assessments, setAssessments] = useState([]);
  const [apiError, setApiError] = useState("");
  const [documents, setDocuments] = useState([]);
  const [analysis, setAnalysis] = useState(null);
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploadMessage, setUploadMessage] = useState("");
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    async function loadDashboardData() {
      try {
        const organizationData = await getOrganizations();
        const assessmentData = await getAssessments();

        setOrganizations(organizationData);
        setAssessments(assessmentData);

        if (assessmentData.length > 0) {
          const assessmentId = assessmentData[0].id;

          const documentData = await getDocuments(assessmentId);
          const analysisData = await getESGAnalysis(assessmentId);

          setDocuments(documentData);
          setAnalysis(analysisData);
        }
      } catch (error) {
        setApiError(error.message);
        console.error("API connection error:", error);
      }
    }

    loadDashboardData();
  }, []);

  async function handleUpload() {
    if (!selectedFile) {
      setUploadMessage("Please select a file first.");
      return;
    }

    if (assessments.length === 0) {
      setUploadMessage("Create an assessment before uploading.");
      return;
    }

    try {
      setUploading(true);
      setUploadMessage("");

      const assessmentId = assessments[0].id;

      await uploadDocument(assessmentId, selectedFile);

      const updatedDocuments = await getDocuments(assessmentId);
      const updatedAnalysis = await getESGAnalysis(assessmentId);

      setDocuments(updatedDocuments);
      setAnalysis(updatedAnalysis);
      setSelectedFile(null);
      setUploadMessage("Document uploaded and analyzed successfully.");
    } catch (error) {
      setUploadMessage(error.message);
    } finally {
      setUploading(false);
    }
  }

  const menuItems = [
    "Overview",
    "Organizations",
    "Assessments",
    "Documents",
    "ESG Analysis"
  ];

  
    // Combine all extracted ESG metrics
    const allMetrics = (analysis?.results || []).flatMap((item) =>
      Object.entries(item.analysis.metrics).flatMap(([category, metrics]) =>
        metrics.map((metric) => ({
          ...metric,
          category,
          filename: item.filename
        }))
      )
    );

    // Remove identical metric records
    const uniqueMetrics = allMetrics.filter(
      (metric, index, self) =>
        index === self.findIndex(
          (item) =>
            item.metric === metric.metric &&
            item.category === metric.category &&
            String(item.value) === String(metric.value) &&
            item.unit === metric.unit
        )
    );

    // Calculate unique ESG category totals
    const categorySummary = uniqueMetrics.reduce(
      (summary, metric) => {
        if (summary[metric.category] !== undefined) {
          summary[metric.category] += 1;
        }
        return summary;
      },
      {
        Environmental: 0,
        Social: 0,
        Governance: 0
      }
    );

    const totalMetrics = uniqueMetrics.length;

    const getMetricTotal = (metricName) => {
      return uniqueMetrics
        .filter(
          (metric) =>
            metric.metric.toLowerCase() === metricName.toLowerCase()
        )
        .reduce((total, metric) => total + Number(metric.value || 0), 0);
    };

    const [selectedCategory, setSelectedCategory] = useState("All");

    const filteredMetrics =
      selectedCategory === "All"
        ? uniqueMetrics
        : uniqueMetrics.filter(
            (metric) => metric.category === selectedCategory
          );

    const chartData = [
      {
        category: "Environmental",
        count: categorySummary.Environmental
      },
      {
        category: "Social",
        count: categorySummary.Social
      },
      {
        category: "Governance",
        count: categorySummary.Governance
      }
    ];


    const metricInsights = [
      {
        label: "Electricity Consumption",
        value: getMetricTotal("Electricity Consumption"),
        unit: "kWh"
      },
      {
        label: "Water Consumption",
        value: getMetricTotal("Water Consumption"),
        unit: "Litres"
      },
      {
        label: "Carbon Emissions",
        value: getMetricTotal("Carbon Emissions"),
        unit: "tCO2e"
      },
      {
        label: "Employee Training Hours",
        value: getMetricTotal("Employee Training Hours"),
        unit: "Hours"
      },
      {
        label: "Ethics Training Completion",
        value: getMetricTotal("Ethics Training Completion"),
        unit: "%"
      }
    ];

    const leadingCategory = Object.entries(categorySummary).sort(
      (a, b) => b[1] - a[1]
    )[0];

    const esgInsights = [
      `The platform identified ${totalMetrics} ESG metrics across ${documents.length} uploaded documents.`,

      `${leadingCategory[0]} has the highest number of identified metrics, with ${leadingCategory[1]} records.`,

      `Environmental: ${categorySummary.Environmental}, Social: ${categorySummary.Social}, Governance: ${categorySummary.Governance}.`
    ];
    return (
    <div className="app">

      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">E</div>
          <div>
            <h2>ESG NEXUS</h2>
            <span>INTELLIGENCE PLATFORM</span>
          </div>
        </div>

        <p className="menu-label">WORKSPACE</p>

        <nav>
          {menuItems.map((item) => (
            <button
              key={item}
              className={activePage === item ? "nav-item active" : "nav-item"}
              onClick={() => setActivePage(item)}
            >
              {item}
            </button>
          ))}
        </nav>

        <div className="sidebar-footer">
          <div className="status-dot"></div>
          System Operational
        </div>
      </aside>

      <main className="main-content">

        <header className="topbar">
          <div>
            <p className="breadcrumb">Workspace / {activePage}</p>
            <h2>{activePage}</h2>
          </div>

          <div className="profile">
            <div className="profile-avatar">A</div>
            <span>Administrator</span>
          </div>
        </header>

        {activePage === "Overview" && (
        <section className="welcome">
          <div>
            <p className="eyebrow">ESG INTELLIGENCE</p>
            <h1>Welcome to ESG Nexus</h1>
            <p>
              Monitor sustainability performance and manage ESG assessments
              from one unified workspace.
            </p>
          </div>

          <div className="welcome-tag">
            ESG MANAGEMENT
          </div>
         </section>
)}

        {apiError && (
          <p className="error-message">
            API Error: {apiError}
          </p>
        )}

        {activePage === "Overview" && (
          <section className="stats-grid">

          <div className="stat-card">
            <span>Organizations</span>
            <h2>{organizations.length.toString().padStart(2, "0")}</h2>
            <p>Registered organizations</p>
          </div>

          <div className="stat-card">
            <span>Assessments</span>
            <h2>{assessments.length.toString().padStart(2, "0")}</h2>
            <p>Total ESG assessments</p>
          </div>

          <div className="stat-card">
            <span>Documents</span>
            <h2>{documents.length.toString().padStart(2, "0")}</h2>
            <p>Uploaded ESG documents</p>
          </div>

          <div className="stat-card">
            <span>Metrics Identified</span>
            <h2>{totalMetrics.toString().padStart(2, "0")}</h2>
            <p>Extracted ESG indicators</p>
          </div>

          </section>
        )}


        {activePage === "Organizations" && (
          <section className="analysis-section">
            <div className="section-heading">
              <div>
                <p className="eyebrow">ESG MANAGEMENT</p>
                <h2>Registered Organizations</h2>
              </div>
              <span className="sample-label">
                {organizations.length} organizations
              </span>
            </div>

            <div className="panel">
              {organizations.length === 0 ? (
                <p>No organizations registered yet.</p>
              ) : (
                <div style={{ overflowX: "auto" }}>
                  <table style={{ width: "100%", borderCollapse: "collapse" }}>
                    <thead>
                      <tr>
                        <th>Organization</th>
                        <th>Industry</th>
                        <th>Location</th>
                      </tr>
                    </thead>
                    <tbody>
                      {organizations.map((organization) => (
                        <tr key={organization.id}>
                          <td>
                            {organization.organization_name ||
                              organization.name ||
                              "Unnamed organization"}
                          </td>
                          <td>{organization.industry || "-"}</td>
                          <td>
                            {organization.location ||
                              organization.address ||
                              "-"}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </section>
        )}

        {activePage === "Assessments" && (
          <section className="analysis-section">
            <div className="section-heading">
              <div>
                <p className="eyebrow">ESG MANAGEMENT</p>
                <h2>ESG Assessments</h2>
              </div>
              <span className="sample-label">
                {assessments.length} assessments
              </span>
            </div>

            <div className="panel">
              {assessments.length === 0 ? (
                <p>No assessments available yet.</p>
              ) : (
                <div style={{ overflowX: "auto" }}>
                  <table style={{ width: "100%", borderCollapse: "collapse" }}>
                    <thead>
                      <tr>
                        <th>Assessment</th>
                        <th>Reporting Year</th>
                        <th>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {assessments.map((assessment) => (
                        <tr key={assessment.id}>
                          <td>
                            {assessment.assessment_name ||
                              assessment.name ||
                              "ESG Assessment"}
                          </td>
                          <td>{assessment.reporting_year || "-"}</td>
                          <td>{assessment.status || "-"}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </section>
        )}

        {activePage === "Documents" && (
          <section className="analysis-section">
            <div className="section-heading">
              <div>
                <p className="eyebrow">DOCUMENT MANAGEMENT</p>
                <h2>Upload ESG Documents</h2>
              </div>
            </div>

            <div className="panel">
              <p>Select a PDF, Excel, Word, or CSV document.</p>

              <input
                type="file"
                accept=".pdf,.xlsx,.xls,.docx,.doc,.csv"
                onChange={(event) => {
                  setSelectedFile(event.target.files[0] || null);
                  setUploadMessage("");
                }}
              />

              {selectedFile && (
                <p>Selected file: {selectedFile.name}</p>
              )}

              <button
                onClick={handleUpload}
                disabled={uploading}
              >
                {uploading ? "Uploading..." : "Upload Document"}
              </button>

              {uploadMessage && (
                <p>{uploadMessage}</p>
              )}
            </div>

            <div className="panel">
              <h3>Uploaded Documents</h3>

              {documents.length === 0 ? (
                <p>No documents uploaded yet.</p>
              ) : (
                <div style={{ overflowX: "auto" }}>
                  <table style={{ width: "100%", borderCollapse: "collapse" }}>
                    <thead>
                      <tr>
                        <th>Document Name</th>
                        <th>File Size</th>
                        <th>Upload Date</th>
                        <th>Assessment ID</th>
                      </tr>
                    </thead>

                    <tbody>
                      {documents.map((document) => (
                        <tr key={document.id}>
                          <td>{document.original_filename}</td>

                          <td>
                            {(document.file_size / 1024).toFixed(2)} KB
                          </td>

                          <td>
                            {new Date(document.uploaded_at).toLocaleDateString()}
                          </td>

                          <td>
                            {document.assessment_id.slice(0, 8)}...
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </section>
        )}
        
        
        {activePage === "ESG Analysis" && (
          <section className="analysis-section">
            <div className="section-heading">
              <div>
                <p className="eyebrow">ESG INTELLIGENCE</p>
                <h2>Extracted ESG Metrics</h2>
              </div>
              <span className="sample-label">
                {filteredMetrics.length} metrics identified
              </span>
            </div>

            {/* ESG Summary Cards */}
            <div className="stats-grid">
              <div className="stat-card">
                <p>Environmental</p>
                <h2>{categorySummary.Environmental}</h2>
                <span>Metrics identified</span>
              </div>

              <div className="stat-card">
                <p>Social</p>
                <h2>{categorySummary.Social}</h2>
                <span>Metrics identified</span>
              </div>

              <div className="stat-card">
                <p>Governance</p>
                <h2>{categorySummary.Governance}</h2>
                <span>Metrics identified</span>
              </div>
            </div>

            {/* ESG Distribution Chart */}
            <div className="panel" style={{ marginBottom: "20px" }}>
              <h3>ESG Category Distribution</h3>

              <div style={{ width: "100%", height: "300px" }}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="category" />
                    <YAxis allowDecimals={false} />
                    <Tooltip />
                    <Bar dataKey="count" fill="#1f5135" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Key ESG Metrics */}
              <div className="panel" style={{ marginBottom: "20px" }}>
                <p className="eyebrow">METRIC PERFORMANCE</p>
                <h3>Key ESG Metrics</h3>

                <div className="stats-grid">
                  {metricInsights.map((item) => (
                    <div className="stat-card" key={item.label}>
                      <p>{item.label}</p>
                      <h2>{item.value.toLocaleString()}</h2>
                      <span>{item.unit}</span>
                    </div>
                  ))}
                </div>
              </div>

            {/* Category Filters */}

            <div className="panel" style={{ marginBottom: "20px" }}>
              <p className="eyebrow">AUTOMATED ANALYSIS</p>
              <h3>ESG Insights</h3>

              <div style={{ display: "grid", gap: "14px", marginTop: "16px" }}>
                {esgInsights.map((insight, index) => (
                  <div
                    key={index}
                    style={{
                      padding: "14px",
                      background: "#f3f7f3",
                      borderRadius: "8px",
                      borderLeft: "4px solid #1f5135"
                    }}
                  >
                    <p style={{ margin: 0 }}>{insight}</p>
                  </div>
                ))}
              </div>
            </div>
            <div style={{
              display: "flex",
              gap: "10px",
              marginBottom: "16px",
              flexWrap: "wrap"
            }}>
              {["All", "Environmental", "Social", "Governance"].map((category) => (
                <button
                  key={category}
                  onClick={() => setSelectedCategory(category)}
                  style={{
                    padding: "8px 16px",
                    borderRadius: "6px",
                    border: "1px solid #ccc",
                    cursor: "pointer",
                    background: selectedCategory === category ? "#1f5135" : "#fff",
                    color: selectedCategory === category ? "#fff" : "#333"
                  }}
                >
                  {category}
                </button>
              ))}
            </div>

            {/* Metrics Table */}
            <div className="panel">
              {filteredMetrics.length === 0 ? (
                <p>No ESG metrics available.</p>
              ) : (
                <div style={{ overflowX: "auto" }}>
                  <table style={{ width: "100%", borderCollapse: "collapse" }}>
                    <thead>
                      <tr>
                        <th>Metric</th>
                        <th>Category</th>
                        <th>Value</th>
                        <th>Unit</th>
                        <th>Source Document</th>
                      </tr>
                    </thead>

                    <tbody>
                      {filteredMetrics.map((metric, index) => (
                        <tr key={`${metric.filename}-${index}`}>
                          <td>{metric.metric}</td>
                          <td>{metric.category}</td>
                          <td>{metric.value ?? "-"}</td>
                          <td>{metric.unit ?? "-"}</td>
                          <td>{metric.filename}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </section>
        )}

        {activePage === "Overview" && (
          <section className="analysis-section">

          <div className="section-heading">
            <div>
              <p className="eyebrow">PERFORMANCE OVERVIEW</p>
              <h2>ESG Classification</h2>
            </div>

            <span className="sample-label">Live assessment data</span>
          </div>

          <div className="esg-grid">

            <div className="esg-card environmental">
              <span className="category-label">ENVIRONMENTAL</span>
              <h1>{categorySummary.Environmental.toString().padStart(2, "0")}</h1>
              <p>Environmental metrics identified</p>
            </div>

            <div className="esg-card social">
              <span className="category-label">SOCIAL</span>
              <h1>{categorySummary.Social.toString().padStart(2, "0")}</h1>
              <p>Social metrics identified</p>
            </div>

            <div className="esg-card governance">
              <span className="category-label">GOVERNANCE</span>
              <h1>{categorySummary.Governance.toString().padStart(2, "0")}</h1>
              <p>Governance metrics identified</p>
            </div>

          </div>

          </section>
        )}

        {activePage === "Overview" && (
          <section className="bottom-section">

          <div className="panel">
            <p className="eyebrow">CURRENT ASSESSMENT</p>
            <h3>
              {assessments.length > 0
                ? assessments[0].assessment_name
                : "No assessment available"}
            </h3>
            <p>
              Reporting year:{" "}
              {assessments.length > 0
                ? assessments[0].reporting_year
                : "-"}
            </p>
            <span className="draft-status">
              {assessments.length > 0
                ? assessments[0].status.toUpperCase()
                : "NO DATA"}
            </span>
          </div>

          <div className="panel">
            <p className="eyebrow">DOCUMENT PROCESSING</p>
            <h3>Document Analysis</h3>
            <p>
              {documents.length} document(s) uploaded
            </p>
            <span className="success-status">
              {analysis ? "Analysis completed" : "Awaiting analysis"}
            </span>
          </div>

          </section>
        )}

        <footer>
          ESG NEXUS · ESG Intelligence Platform
        </footer>

      </main>
    </div>
  );
}

export default App;
