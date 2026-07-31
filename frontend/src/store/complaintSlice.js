import { createSlice } from "@reduxjs/toolkit";

// The complaint form's fields — the single source of truth the form binds to.
const emptyForm = {
  complaint_source: "",
  customer_name: "",
  product_name: "",
  product_strength: "",
  batch_number: "",
  manufacturing_date: "",
  expiry_date: "",
  quantity_affected: "",
  complaint_type: "",
  complaint_date: "",
  description: "",
  initial_severity: "",
  priority: "",
};

const initialState = {
  form: { ...emptyForm },
  status: "Pending Triage",
  saveState: "idle", // idle | saving | saved | error
  saveError: null,
  savedId: null,
};

const complaintSlice = createSlice({
  name: "complaint",
  initialState,
  reducers: {
    setField(state, action) {
      const { name, value } = action.payload;
      state.form[name] = value;
    },
    // Called when the AI agent returns extracted fields.
    populateFromAI(state, action) {
      const extracted = action.payload || {};
      Object.keys(emptyForm).forEach((key) => {
        if (extracted[key] !== undefined && extracted[key] !== null) {
          state.form[key] = extracted[key];
        }
      });
    },
    resetForm() {
      return { ...initialState, form: { ...emptyForm } };
    },
    saveStart(state) {
      state.saveState = "saving";
      state.saveError = null;
    },
    saveSuccess(state, action) {
      state.saveState = "saved";
      state.savedId = action.payload?.id ?? null;
    },
    saveFailure(state, action) {
      state.saveState = "error";
      state.saveError = action.payload;
    },
  },
});

export const {
  setField,
  populateFromAI,
  resetForm,
  saveStart,
  saveSuccess,
  saveFailure,
} = complaintSlice.actions;
export default complaintSlice.reducer;
