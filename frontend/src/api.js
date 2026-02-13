const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000";

export async function listFiles() {
  const res = await fetch(`${API_BASE}/api/files`);
  if (!res.ok) throw new Error("Failed to load files");
  return res.json();
}

export async function uploadFile(file) {
  const form = new FormData();
  form.append("file", file);

  const res = await fetch(`${API_BASE}/api/upload`, {
    method: "POST",
    body: form,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || "Upload failed");
  }
  return res.json();
}

export async function askQuestion(payload) {
  const res = await fetch(`${API_BASE}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("Chat request failed");
  return res.json();
}

export async function summarize(file_id) {
  const res = await fetch(`${API_BASE}/api/summary`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ file_id }),
  });
  if (!res.ok) throw new Error("Summary request failed");
  return res.json();
}

export async function getTopicTimestamps(file_id, topic) {
  const res = await fetch(`${API_BASE}/api/timestamps`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ file_id, topic, top_k: 5 }),
  });
  if (!res.ok) throw new Error("Topic timestamp request failed");
  return res.json();
}

export function mediaUrl(fileId) {
  return `${API_BASE}/api/media/${fileId}`;
}
