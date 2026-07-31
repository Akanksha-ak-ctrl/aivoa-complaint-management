import { configureStore } from "@reduxjs/toolkit";

import aiReducer from "./aiSlice";
import complaintReducer from "./complaintSlice";

export const store = configureStore({
  reducer: {
    complaint: complaintReducer,
    ai: aiReducer,
  },
});
