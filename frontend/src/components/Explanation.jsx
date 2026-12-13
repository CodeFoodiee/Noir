
import { useState } from "react";
import { ChevronDown, Lightbulb } from "lucide-react";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";


export default function Explanation({ explanation }) {

    const shouldReduceMotion = useReducedMotion();

    const [isOpen, setIsOpen] = useState(false);

    if (!explanation) return null;

    const groups = [
        { label: "Shared genres", values: explanation.genres },
        { label: "Shared cast", values: explanation.cast },
        { label: "Shared directors", values: explanation.directors },
        { label: "Shared keywords", values: explanation.keywords },
    ].filter((group) => group.values?.length > 0);

    return (
        <div className="explanation">

            <button
                type="button"
                className="explanation-button"
                aria-expanded={isOpen}
                onClick={() => setIsOpen(!isOpen)}
            >
                <Lightbulb size={15} />

                <span>Why this movie?</span>

                <ChevronDown
                    size={15}
                    className={isOpen ? "rotated" : ""}
                />
            </button>

            <AnimatePresence>

                {isOpen && (
                    <motion.div
                        className="explanation-content"
                        initial={shouldReduceMotion? false:{ height: 0, opacity: 0 }}
                        animate={{ height: "auto", opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        transition={{ duration:shouldReduceMotion? 0 : 0.4 }}
                    >

                        {groups.length === 0 ? (
                            <p className="explanation-empty">
                                No shared metadata features found.
                            </p>
                        ) : (
                            groups.map((group) => (
                                <div
                                    className="explanation-group"
                                    key={group.label}
                                >
                                    <div className="explanation-label">
                                        {group.label}
                                    </div>

                                    <div className="explanation-tags">
                                        {group.values.map((value) => (
                                            <span
                                                className="explanation-tag"
                                                key={value}
                                            >
                                                {value}
                                            </span>
                                        ))}
                                    </div>
                                </div>
                            ))
                        )}

                    </motion.div>
                )}

            </AnimatePresence>

        </div>
    );
}
