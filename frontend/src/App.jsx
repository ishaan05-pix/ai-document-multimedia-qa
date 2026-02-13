import { useEffect, useMemo, useRef, useState } from "react";
import {
  askQuestion,
  getTopicTimestamps,
  listFiles,
  mediaUrl,
  summarize,
  uploadFile,
} from "./api";

export default function App() {
  const [files, setFiles] = useState([]);
  const [selectedFile, setSelectedFile] = useState("");
  const [question, setQuestion] = useState("");
  const [topic, setTopic] = useState("");
  const [summary, setSummary] = useState("");
  const [chatResult, setChatResult] = useState(null);
  const [timestamps, setTimestamps] = useState([]);
  const [isBusy, setIsBusy] = useState(false);
  const [error, setError] = useState("");

  const mediaRef = useRef(null);

  const selectedMeta = useMemo(
    () => files.find((f) => f.file_id === selectedFile),
    [files, selectedFile]
  );

  useEffect(() => {
    refreshFiles();
  }, []);

  async function refreshFiles() {
    try {
      const rows = await listFiles();
      setFiles(rows);
      if (!selectedFile && rows[0]) {
        setSelectedFile(rows[0].file_id);
      }
    } catch (e) {
      setError(String(e.message || e));
    }
  }

  async function handleUpload(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    setError("");
    setIsBusy(true);
    try {
      const out = await uploadFile(file);
      await refreshFiles();
      setSelectedFile(out.file_id);
    } catch (err) {
      setError(String(err.message || err));
    } finally {
      setIsBusy(false);
      e.target.value = "";
    }
  }

  async function handleAsk() {
    if (!selectedFile || !question.trim()) return;
    setError("");
    setIsBusy(true);
    try {
      const out = await askQuestion({
        question,
        file_id: selectedFile,
        top_k: 8,
      });
      setChatResult(out);
    } catch (err) {
      setError(String(err.message || err));
    } finally {
      setIsBusy(false);
    }
  }

  async function handleSummary() {
    if (!selectedFile) return;
    setError("");
    setIsBusy(true);
    try {
      const out = await summarize(selectedFile);
      setSummary(out.summary);
    } catch (err) {
      setError(String(err.message || err));
    } finally {
      setIsBusy(false);
    }
  }

  async function handleTopicLookup() {
    if (!selectedFile || !topic.trim()) return;
    setError("");
    setIsBusy(true);
    try {
      const out = await getTopicTimestamps(selectedFile, topic);
      setTimestamps(out.matches || []);
    } catch (err) {
      setError(String(err.message || err));
    } finally {
      setIsBusy(false);
    }
  }

  function playAt(second) {
    if (!mediaRef.current) return;
    mediaRef.current.currentTime = Number(second || 0);
    mediaRef.current.play();
  }

  return (
    <main className="page">
      <header className="hero">
        <h1>AI Document and Multimedia Q&A</h1>
        <p>Upload PDF, audio, or video. Ask questions, summarize content, and jump to exact timestamps.</p>
      </header>

      <section className="panel">
        <label className="file-upload">
          <span>Upload File</span>
          <input type="file" accept=".pdf,.mp3,.wav,.m4a,.flac,.ogg,.mp4,.mov,.mkv,.webm" onChange={handleUpload} />
        </label>

        <label>
          Select Uploaded File
          <select value={selectedFile} onChange={(e) => setSelectedFile(e.target.value)}>
            <option value="">Choose file</option>
            {files.map((file) => (
              <option key={file.file_id} value={file.file_id}>
                {file.filename} ({file.media_kind})
              </option>
            ))}
          </select>
        </label>
      </section>

      {selectedMeta && selectedMeta.media_kind !== "pdf" && (
        <section className="panel">
          <h2>Media Preview</h2>
          {selectedMeta.media_kind === "audio" ? (
            <audio ref={mediaRef} controls src={mediaUrl(selectedMeta.file_id)} />
          ) : (
            <video ref={mediaRef} controls src={mediaUrl(selectedMeta.file_id)} />
          )}
        </section>
      )}

      <section className="grid">
        <article className="panel">
          <h2>Chatbot</h2>
          <textarea
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            rows={4}
            placeholder="Ask something about the selected file"
          />
          <button onClick={handleAsk} disabled={isBusy}>Ask</button>

          {chatResult && (
            <div className="result chat-answer">
              <p><strong>Answer:</strong></p>
              <pre>{chatResult.answer}</pre>
              {chatResult.timestamp != null && (
                <button onClick={() => playAt(chatResult.timestamp)}>
                  Play from {Math.floor(chatResult.timestamp)}s
                </button>
              )}
            </div>
          )}
        </article>

        <article className="panel">
          <h2>Summary</h2>
          <button onClick={handleSummary} disabled={isBusy || !selectedFile}>Generate Summary</button>
          {summary && <pre className="result summary-box">{summary}</pre>}
        </article>
      </section>

      <section className="panel">
        <h2>Topic Timestamps</h2>
        <div className="row">
          <input
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="Find where this topic appears"
          />
          <button onClick={handleTopicLookup} disabled={isBusy}>Find</button>
        </div>

        <ul className="timeline">
          {timestamps.map((item, idx) => (
            <li key={`${item.start_time}-${idx}`}>
              <span>
                {item.start_hhmmss} - {item.end_hhmmss}
              </span>
              <p>{item.text}</p>
              <button onClick={() => playAt(item.start_time)}>Play</button>
            </li>
          ))}
        </ul>
      </section>

      {isBusy && <p className="status">Working...</p>}
      {error && <p className="error">{error}</p>}
    </main>
  );
}
