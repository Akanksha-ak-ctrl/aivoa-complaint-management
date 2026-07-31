import React from "react";
import { useSelector } from "react-redux";

// Renders the AI Risk Classification result (bonus feature).
export default function RiskAssessment() {
  const risk = useSelector((s) => s.ai.risk);
  if (!risk) return null;

  const level = (risk.risk_level || "Unknown").toLowerCase();
  return (
    <div className="risk-card">
      <div className="risk-head">
        <span className="risk-title">AI Risk Assessment</span>
        <span className={`risk-badge risk-${level}`}>{risk.risk_level}</span>
      </div>

      <div className="risk-metrics">
        <div>
          <span className="risk-metric-label">Patient Safety</span>
          <span className="risk-metric-value">{risk.patient_safety_impact}</span>
        </div>
        <div>
          <span className="risk-metric-label">Priority</span>
          <span className="risk-metric-value">{risk.recommended_priority}</span>
        </div>
        <div>
          <span className="risk-metric-label">Reportable</span>
          <span className="risk-metric-value">
            {risk.regulatory_reportable ? "Yes" : "No"}
          </span>
        </div>
      </div>

      {risk.rationale && <p className="risk-rationale">{risk.rationale}</p>}

      {Array.isArray(risk.key_factors) && risk.key_factors.length > 0 && (
        <div className="risk-factors">
          {risk.key_factors.map((f, i) => (
            <span key={i} className="chip">
              {f}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}
