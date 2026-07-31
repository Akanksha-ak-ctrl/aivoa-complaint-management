// Thin API client for the FastAPI backend.
const BASE = import.meta.env.VITE_API_BASE || "";

async function handle(res) {
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch (e) {
      /* ignore */
    }
    throw new Error(detail);
  }
  return res.json();
}

export const api = {
  analyzeText: (text) =>
    fetch(`${BASE}/api/ai/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    }).then(handle),

  analyzeDocument: (file) => {
    const form = new FormData();
    form.append("file", file);
    return fetch(`${BASE}/api/ai/analyze-document`, {
      method: "POST",
      body: form,
    }).then(handle);
  },

  chat: (message, context) =>
    fetch(`${BASE}/api/ai/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, context }),
    }).then(handle),

  saveComplaint: (payload) =>
    fetch(`${BASE}/api/complaints`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }).then(handle),
};
