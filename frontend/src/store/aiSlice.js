import { createSlice } from "@reduxjs/toolkit";

const initialState = {
  extractionState: "idle", // idle | analyzing | done | error
  progress: 0,
  engine: null,
  notes: [],
  risk: null, // { risk_level, patient_safety_impact, ... }
  error: null,
  messages: [
    {
      role: "assistant",
      text: "Upload a complaint document or paste text above. I'll automatically extract the details and populate the form for you.",
    },
  ],
  chatPending: false,
};

const aiSlice = createSlice({
  name: "ai",
  initialState,
  reducers: {
    analyzeStart(state) {
      state.extractionState = "analyzing";
      state.progress = 10;
      state.error = null;
    },
    setProgress(state, action) {
      state.progress = action.payload;
    },
    analyzeSuccess(state, action) {
      const { risk, engine, notes } = action.payload;
      state.extractionState = "done";
      state.progress = 100;
      state.risk = risk;
      state.engine = engine;
      state.notes = notes || [];
      state.messages.push({
        role: "assistant",
        text:
          `Done — I extracted the complaint details and populated the form. ` +
          `Risk classified as ${risk?.risk_level || "Unknown"} ` +
          `(${engine}).`,
      });
    },
    analyzeFailure(state, action) {
      state.extractionState = "error";
      state.progress = 0;
      state.error = action.payload;
      state.messages.push({
        role: "assistant",
        text: `Sorry, extraction failed: ${action.payload}`,
      });
    },
    pushUserMessage(state, action) {
      state.messages.push({ role: "user", text: action.payload });
      state.chatPending = true;
    },
    pushAssistantMessage(state, action) {
      state.messages.push({ role: "assistant", text: action.payload });
      state.chatPending = false;
    },
    resetAI() {
      return { ...initialState, messages: [...initialState.messages] };
    },
  },
});

export const {
  analyzeStart,
  setProgress,
  analyzeSuccess,
  analyzeFailure,
  pushUserMessage,
  pushAssistantMessage,
  resetAI,
} = aiSlice.actions;
export default aiSlice.reducer;
