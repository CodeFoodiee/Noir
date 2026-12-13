import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { MotionConfig } from "motion/react";

import "./styles/global.css";
import App from "./App.jsx";
import ErrorBoundary from "./components/ErrorBoundary";

createRoot(document.getElementById("root")).render(
    <StrictMode>
        <ErrorBoundary>
            <MotionConfig reducedMotion="user">
                <App />
            </MotionConfig>
        </ErrorBoundary>
    </StrictMode>
);