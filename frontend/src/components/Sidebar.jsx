import { useId, useState, useSyncExternalStore } from "react";
import { SlidersHorizontal, ChevronDown } from "lucide-react";
import { motion, useReducedMotion } from "motion/react";


function subscribeToMobile(callback) {
    const media = window.matchMedia("(max-width: 768px)");

    media.addEventListener("change", callback);

    return () => {
        media.removeEventListener("change", callback);
    };
}

function getMobileSnapshot() {
    return window.matchMedia("(max-width: 768px)").matches;
}

export default function Sidebar({
    topN,
    setTopN,
    showScores,
    setShowScores,
    showExplanations,
    setShowExplanations,
}) {
    const [expanded, setExpanded] = useState(false);
    const panelId = useId();

    const isMobile = useSyncExternalStore(
        subscribeToMobile,
        getMobileSnapshot
    );

    const shouldReduceMotion = useReducedMotion();

    const disableAnimation = isMobile || shouldReduceMotion;

    return (

            <motion.aside
                className="preferences-sidebar"
                initial={
                    disableAnimation
                        ? false
                        : { x: -300, opacity: 0 }
                }
                animate={{ x: 0, opacity: 1 }}
                exit={
                    disableAnimation
                        ? { x: 0, opacity: 1 }
                        : { x: -300, opacity: 0 }
                }
                transition={{
                    duration: disableAnimation ? 0 : 1.5,
                    ease: [0.65, 0, 0.22, 1],
                }}
            >

            <div className="sidebar-heading">
                <SlidersHorizontal size={20} />
                <h2>Preferences</h2>
            </div>

            <button
                type="button"
                className="mobile-preferences-toggle"
                aria-expanded={expanded}
                aria-controls={panelId}
                onClick={() => setExpanded(value => !value)}
            >
                <SlidersHorizontal size={20} aria-hidden="true" />
                <span>Preferences</span>
                <ChevronDown size={18} aria-hidden="true" />
            </button>

            <div id={panelId} className={`preferences-panel ${expanded ? "is-expanded" : ""}`}>
                <div className="preferences-panel-inner">
                    <p className="sidebar-description">
                        Personalise your discovery experience.
                    </p>

                    <div className="sidebar-divider" />

                    {/* Recommendation count */}

                    <div className="preference-group">

                        <div className="preference-label">
                            <label htmlFor="recommendation-count">
                                Number of recommendations
                            </label>

                            <span className="preference-value">
                                {topN}
                            </span>
                        </div>

                        <input
                            id="recommendation-count"
                            type="range"
                            min="5"
                            max="40"
                            step="5"
                            value={topN}
                            onChange={(event) =>
                                setTopN(Number(event.target.value))
                            }
                            className="recommendation-slider"
                            style={{
                                "--progress": `${((topN - 5) / (40-5)) * 100}%`,    // ((topN - min) / (max-min)) * 100
                            }}
                        />

                        <div className="slider-labels">
                            <span>5</span>
                            <span>10</span>
                            <span>15</span>
                            <span>20</span>
                            <span>25</span>
                            <span>30</span>
                            <span>35</span>
                            <span>40</span>
                        </div>

                    </div>

                    {/* Similarity scores */}

                    <label className="preference-toggle">
                        <span>Show similarity scores</span>

                        <input
                            type="checkbox"
                            checked={showScores}
                            onChange={(event) =>
                                setShowScores(event.target.checked)
                            }
                        />

                        <span className="toggle-switch" />
                    </label>

                    {/* Explainability */}

                    <label className="preference-toggle">
                        <span>Explain recommendations</span>

                        <input
                            type="checkbox"
                            checked={showExplanations}
                            onChange={(event) =>
                                setShowExplanations(event.target.checked)
                            }
                        />

                        <span className="toggle-switch" />
                    </label>

                    <div className="sidebar-divider" />

                    <div className="sidebar-information">

                        <span>Recommendation method</span>

                        <p>Content-Based Filtering</p>

                        <span>Similarity algorithm</span>

                        <p>Cosine Similarity</p>

                    </div>

                    <div className="sidebar-divider" />

                    <div className="sidebar-version">
                        NOIR. | Version 2.0
                    </div>

                </div>
            </div>
        </motion.aside>
    );
}
