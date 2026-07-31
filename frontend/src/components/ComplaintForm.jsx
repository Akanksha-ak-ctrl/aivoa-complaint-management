import React from "react";
import { useDispatch, useSelector } from "react-redux";

import { resetForm, setField } from "../store/complaintSlice";
import { resetAI } from "../store/aiSlice";
import { saveComplaint } from "../store/thunks";

// A single labelled input bound to the Redux form state.
function Field({ label, name, type = "text", placeholder, options, textarea }) {
  const dispatch = useDispatch();
  const value = useSelector((s) => s.complaint.form[name]);
  const analyzing = useSelector((s) => s.ai.extractionState === "analyzing");
  const ph = analyzing && !value ? "Awaiting AI extraction…" : placeholder || "";

  const onChange = (e) => dispatch(setField({ name, value: e.target.value }));

  return (
    <div className="field">
      <label htmlFor={name}>{label}</label>
      {options ? (
        <select id={name} value={value} onChange={onChange}>
          <option value="">{ph || "Select…"}</option>
          {options.map((o) => (
            <option key={o} value={o}>
              {o}
            </option>
          ))}
        </select>
      ) : textarea ? (
        <textarea id={name} value={value} placeholder={ph} onChange={onChange} rows={3} />
      ) : (
        <input id={name} type={type} value={value} placeholder={ph} onChange={onChange} />
      )}
    </div>
  );
}

function SectionTitle({ n, children }) {
  return (
    <h3 className="section-title">
      <span className="section-num">{n}</span> {children}
    </h3>
  );
}

export default function ComplaintForm() {
  const dispatch = useDispatch();
  const form = useSelector((s) => s.complaint.form);
  const risk = useSelector((s) => s.ai.risk);
  const saveState = useSelector((s) => s.complaint.saveState);
  const savedId = useSelector((s) => s.complaint.savedId);
  const status = useSelector((s) => s.complaint.status);

  const onSave = () => dispatch(saveComplaint(form, risk));
  const onReset = () => {
    dispatch(resetForm());
    dispatch(resetAI());
  };

  return (
    <div className="card">
      <div className="card-head">
        <div>
          <h2>Log Customer Complaint</h2>
          <p className="subtle">API &amp; FDF Quality Assurance Module</p>
        </div>
        <span className="pill pill-warning">{status}</span>
      </div>

      <SectionTitle n="1">Origin &amp; Customer Details</SectionTitle>
      <div className="grid-2">
        <Field label="Complaint Source" name="complaint_source" />
        <Field label="Customer Name" name="customer_name" />
      </div>

      <SectionTitle n="2">Product &amp; Batch Identification</SectionTitle>
      <div className="grid-2">
        <Field label="Product Name" name="product_name" />
        <Field label="Product Strength/Grade" name="product_strength" />
        <Field label="Batch/Lot Number" name="batch_number" />
        <Field label="Manufacturing Date" name="manufacturing_date" />
        <Field label="Expiry Date" name="expiry_date" />
        <Field label="Quantity Affected" name="quantity_affected" />
      </div>

      <SectionTitle n="3">Complaint Details</SectionTitle>
      <div className="grid-2">
        <Field label="Complaint Type" name="complaint_type" />
        <Field label="Complaint Date" name="complaint_date" />
      </div>
      <Field label="Detailed Complaint Description" name="description" textarea />

      <SectionTitle n="4">Initial Assessment &amp; Priority</SectionTitle>
      <div className="grid-2">
        <Field
          label="Initial Severity"
          name="initial_severity"
          options={["Critical", "Major", "Minor"]}
        />
        <Field
          label="Priority"
          name="priority"
          options={["Urgent", "High", "Medium", "Low"]}
        />
      </div>

      <div className="form-actions">
        <button className="btn btn-ghost" onClick={onReset}>
          ↺ Reset Form
        </button>
        <button className="btn btn-primary" onClick={onSave} disabled={saveState === "saving"}>
          {saveState === "saving" ? "Saving…" : "▣ Save Complaint"}
        </button>
      </div>
      {saveState === "saved" && (
        <p className="save-note ok">Saved complaint #{savedId} to the database.</p>
      )}
      {saveState === "error" && (
        <p className="save-note err">Could not save — is the backend running?</p>
      )}
    </div>
  );
}
