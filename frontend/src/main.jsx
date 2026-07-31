import React from "react";
import ReactDOM from "react-dom/client";
import { Provider } from "react-redux";

import App from "./App";
import { store } from "./store";
import "./styles/index.css";

// react-redux ships without thunk auto-enabled for custom middleware? RTK's
// configureStore includes redux-thunk by default, so our thunk actions work.
ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <Provider store={store}>
      <App />
    </Provider>
  </React.StrictMode>
);
