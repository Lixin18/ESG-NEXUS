const API_BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export async function getOrganizations() {
  const response = await fetch(`${API_BASE_URL}/organizations/`);

  if (!response.ok) {
    throw new Error("Failed to fetch organizations");
  }

  return response.json();
}

export async function getAssessments() {
  const response = await fetch(`${API_BASE_URL}/assessments/`);

  if (!response.ok) {
    throw new Error("Failed to fetch assessments");
  }

  return response.json();
}

export async function getDocuments(assessmentId) {
  const response = await fetch(
    `${API_BASE_URL}/documents/assessment/${assessmentId}`
  );

  if (!response.ok) {
    throw new Error("Failed to fetch documents");
  }

  return response.json();
}

export async function getESGAnalysis(assessmentId) {
  const response = await fetch(
    `${API_BASE_URL}/analysis/assessment/${assessmentId}`
  );

  if (!response.ok) {
    throw new Error("Failed to fetch ESG analysis");
  }

  return response.json();
}

export async function uploadDocument(assessmentId, file) {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(
    `${API_BASE_URL}/documents/upload/${assessmentId}`,
    {
      method: "POST",
      body: formData
    }
  );

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Document upload failed");
  }

  return response.json();
}