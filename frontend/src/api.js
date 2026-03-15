const API_BASE = process.env.REACT_APP_API_URL || "http://localhost:8000";

async function handleResponse(res) {
  const isJson = (res.headers.get("content-type") || "").includes("application/json");
  const body = isJson ? await res.json() : await res.text();
  if (!res.ok) {
    const msg = typeof body === "string" ? body : body?.detail || "Request failed";
    throw new Error(msg);
  }
  return body;
}

export async function predictFile(kind, file) {
  const fd = new FormData();
  fd.append("file", file);
  const res = await fetch(`${API_BASE}/predict/${kind}`, { method: "POST", body: fd });
  return await handleResponse(res);
}

export async function predictText(text) {
  const res = await fetch(`${API_BASE}/predict/text`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text })
  });
  return await handleResponse(res);
}

// --- Agent API Endpoints ---

export async function analyzeMedia({ mediaType, file, text, analysisId }) {
  const formData = new FormData();
  
  // Create payload JSON
  const payload = {
    media_type: mediaType || null,
    analysis_id: analysisId || null,
    text: mediaType === "text" ? text || "" : null
  };
  formData.append("payload", JSON.stringify(payload));
  
  // Add file if provided
  if (mediaType !== "text" && file) {
    formData.append("file", file);
  }
  
  const res = await fetch(`${API_BASE}/api/analyze`, {
    method: "POST",
    body: formData
  });
  return await handleResponse(res);
}

export async function fetchReport(analysisId) {
  const res = await fetch(`${API_BASE}/api/report/${analysisId}`);
  return await handleResponse(res);
}

export async function fetchHistory(limit = 20) {
  const url = new URL(`${API_BASE}/api/history`);
  url.searchParams.set("limit", String(limit));
  const res = await fetch(url.toString());
  return await handleResponse(res);
}

export async function uploadFile(file) {
  const formData = new FormData();
  formData.append("file", file);
  const res = await fetch(`${API_BASE}/api/upload`, {
    method: "POST",
    body: formData
  });
  return await handleResponse(res);
}
