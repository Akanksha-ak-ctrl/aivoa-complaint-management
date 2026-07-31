import React from "react";

import ComplaintForm from "./components/ComplaintForm";
import AIAssistant from "./components/AIAssistant";

export default function App() {
  return (
    <div className="app-shell">
      <header className="app-header">
        <div className="brand">
          <span className="brand-mark">✦</span>
          <div>
            <h1>AI Customer Complaint Management</h1>
            <p>Pharmaceutical QMS · API &amp; FDF Quality Assurance Module</p>
          </div>
        </div>
      </header>

      <main className="panels">
        <section className="panel panel-form">
          <ComplaintForm />
        </section>
        <section className="panel panel-ai">
          <AIAssistant />
        </section>
      </main>
    </div>
  );
}
