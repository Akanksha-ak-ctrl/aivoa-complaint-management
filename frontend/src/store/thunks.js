// Async orchestration (kept out of components). These are plain thunks that
// coordinate the API client with the two slices.
import { api } from "../api/client";
import {
  analyzeFailure,
  analyzeStart,
  analyzeSuccess,
  pushAssistantMessage,
  setProgress,
} from "./aiSlice";
import {
  populateFromAI,
  saveFailure,
  saveStart,
  saveSuccess,
} from "./complaintSlice";

// Fake a progress bar while the request is in flight (the reference UI shows one).
function startProgressTicker(dispatch) {
  let p = 10;
  const id = setInterval(() => {
    p = Math.min(p + Math.random() * 15, 90);
    dispatch(setProgress(Math.round(p)));
  }, 400);
  return () => clearInterval(id);
}

async function runAnalysis(dispatch, promise) {
  dispatch(analyzeStart());
  const stop = startProgressTicker(dispatch);
  try {
    const result = await promise;
    dispatch(populateFromAI(result.extracted));
    dispatch(analyzeSuccess(result));
  } catch (err) {
    dispatch(analyzeFailure(err.message));
  } finally {
    stop();
  }
}

export const analyzeText = (text) => (dispatch) =>
  runAnalysis(dispatch, api.analyzeText(text));

export const analyzeDocument = (file) => (dispatch) =>
  runAnalysis(dispatch, api.analyzeDocument(file));

export const sendChat = (message, context) => async (dispatch) => {
  try {
    const res = await api.chat(message, context);
    dispatch(pushAssistantMessage(res.reply));
  } catch (err) {
    dispatch(pushAssistantMessage(`Error: ${err.message}`));
  }
};

export const saveComplaint = (form, risk) => async (dispatch) => {
  dispatch(saveStart());
  try {
    const payload = {
      ...form,
      risk_level: risk?.risk_level || "",
      risk_rationale: risk?.rationale || "",
      patient_safety_impact: risk?.patient_safety_impact || "",
      regulatory_reportable: !!risk?.regulatory_reportable,
      status: "Pending Triage",
    };
    const saved = await api.saveComplaint(payload);
    dispatch(saveSuccess(saved));
  } catch (err) {
    dispatch(saveFailure(err.message));
  }
};
