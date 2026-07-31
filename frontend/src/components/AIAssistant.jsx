import React, { useRef, useState } from "react";
import { useDispatch, useSelector } from "react-redux";

import { pushUserMessage } from "../store/aiSlice";
import { analyzeDocument, analyzeText, sendChat } from "../store/thunks";
import RiskAssessment from "./RiskAssessment";

export default function AIAssistant() {
  const dispatch = useDispatch();
  const fileRef = useRef(null);
  const [pasteMode, setPasteMode] = useState(false);
  const [pasteText, setPasteText] = useState("");
  const [chatInput, setChatInput] = useState("");
  const [dragOver, setDragOver] = useState(false);

  const { extractionState, progress, engine, messages } = useSelector((s) => s.ai);
  const form = useSelector((s) => s.complaint.form);
  const analyzing = extractionState === "analyzing";

  const onFile = (file) => {
    if (file) dispatch(analyzeDocument(file));
  };

  const onDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    if (e.dataTransfer.files?.[0]) onFile(e.dataTransfer.files[0]);
  };

  const submitPaste = () => {
    if (pasteText.trim()) {
      dispatch(analyzeText(pasteText.trim()));
      setPasteMode(false);
    }
  };

  const submitChat = () => {
    const msg = chatInput.trim();
    if (!msg) return;
    dispatch(pushUserMessage(msg));
    const context = JSON.stringify(form);
    dispatch(sendChat(msg, context));
    setChatInput("");
  };

  return (
    <div className="card ai-card">
      <div className="card-head">
        <div className="ai-title">
          <span className="brand-mark small">✦</span>
          <h2>AI Complaint Intake Assistant</h2>
        </div>
        <span className="pill pill-beta">BETA</span>
      </div>

      {/* Upload / paste */}
      <div
        className={`dropzone ${dragOver ? "drag" : ""}`}
        onDragOver={(e) => {
          e.preventDefault();
          setDragOver(true);
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={onDrop}
      >
        <div className="dropzone-icon">⇪</div>
        <p>
          Drag &amp; drop complaint document here
          <br />
          or{" "}
          <button className="link" onClick={() => fileRef.current?.click()}>
            click to browse
          </button>
        </p>
        <input
          ref={fileRef}
          type="file"
          accept=".pdf,.docx,.txt,.eml"
          hidden
          onChange={(e) => onFile(e.target.files?.[0])}
        />
      </div>

      <div className="or-divider">OR</div>

      {!pasteMode ? (
        <button className="paste-btn" onClick={() => setPasteMode(true)}>
          🖹 Paste Complaint Text / Email
        </button>
      ) : (
        <div className="paste-box">
          <textarea
            rows={5}
            placeholder="Paste the complaint email or text here…"
            value={pasteText}
            onChange={(e) => setPasteText(e.target.value)}
          />
          <div className="paste-actions">
            <button className="btn btn-ghost" onClick={() => setPasteMode(false)}>
              Cancel
            </button>
            <button className="btn btn-primary" onClick={submitPaste}>
              Analyze
            </button>
          </div>
        </div>
      )}

      <p className="support-note">
        Supported formats: PDF, DOCX, TXT, EML · Max file size: 10MB
      </p>

      {/* Progress */}
      {analyzing && (
        <div className="progress-block">
          <div className="progress-head">
            <span>EXTRACTION PROGRESS</span>
            <span>{progress}%</span>
          </div>
          <div className="progress-bar">
            <div className="progress-fill" style={{ width: `${progress}%` }} />
          </div>
          <p className="subtle">Analyzing document content and extracting key details…</p>
        </div>
      )}

      {extractionState === "done" && (
        <p className="engine-note">Extraction engine: {engine}</p>
      )}

      {/* Risk assessment (bonus feature) */}
      <RiskAssessment />

      {/* Chat */}
      <div className="chat">
        <div className="chat-label">AI ASSISTANT</div>
        <div className="chat-log">
          {messages.map((m, i) => (
            <div key={i} className={`bubble ${m.role}`}>
              {m.text}
            </div>
          ))}
        </div>
        <div className="chat-input">
          <input
            placeholder="Ask me anything about this complaint…"
            value={chatInput}
            onChange={(e) => setChatInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && submitChat()}
          />
          <button className="send-btn" onClick={submitChat}>
            ➤
          </button>
        </div>
        <p className="disclaimer">AI responses may contain errors. Please verify information.</p>
      </div>
    </div>
  );
}
