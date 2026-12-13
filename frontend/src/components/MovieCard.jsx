
import { useState, memo } from "react";
import { Star, ChevronDown } from "lucide-react";
import { motion, AnimatePresence, useReducedMotion } from "motion/react";

import Explanation from "./Explanation";


function MovieCard({
    movie,
    showScores,
    showExplanations,
    index,
}) {

    const shouldReduceMotion = useReducedMotion();
    const [imageError, setImageError] = useState(null);
    const [aboutOpen, setAboutOpen] = useState(false);

    const details = movie.details || {};

    return (
        <motion.article
            className="movie-card"
            initial={shouldReduceMotion? false :{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{
                duration: shouldReduceMotion? 0 : 0.5,
                delay:shouldReduceMotion? 0 : (index % 5) * 0.07,
            }}
        >

            <div className="movie-poster-wrapper">

                <img
                    className="movie-poster"
                    src={
                        details.poster && imageError !== details.poster
                            ? details.poster
                            : "/placeholder.svg"
                    }
                    alt={`${movie.title} poster`}
                    loading="lazy"
                    decoding="async"
                    onError={() => {
                        if (details.poster) {
                            setImageError(details.poster);
                        }
                    }}
                />

            </div>

            <h3 className="movie-title">
                {movie.title}
            </h3>

            <div className="movie-metadata">

                {details.rating != null && (
                    <span className="movie-rating">
                        <Star size={13} fill="currentColor" />
                        {details.rating.toFixed(1)}
                    </span>
                )}

                {details.release_date && (
                    <span>
                        {details.release_date.slice(0, 4)}
                    </span>
                )}

                {details.runtime && (
                    <span>{details.runtime} min</span>
                )}

            </div>

            <div className="movie-genres">
                {details.genres?.slice(0, 3).join(" · ")}
            </div>

            {showScores && (
                <div className="similarity-score">
                    Similarity:{" "}
                    {movie.similarity_score.toFixed(4)}
                </div>
            )}

            <div className="movie-about">

            <button
            type="button"
            className="movie-about-button"
            aria-expanded={aboutOpen}
            onClick={() => setAboutOpen(previous => !previous)}
            >
            About

            <motion.span
                animate={{ rotate: aboutOpen ? 180 : 0 }}
                transition={{
                    duration: shouldReduceMotion? 0 : 1.5,
                    ease: [0.65, 0, 0.22, 1],
                }}
            >
            <ChevronDown size={14} />
            </motion.span>

            </button>

            <AnimatePresence initial={false}>
                {aboutOpen && (
                    <motion.div
                        initial={shouldReduceMotion? false:{ height: 0, opacity: 0 }}
                        animate={{ height: "auto", opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        transition={{
                            duration: shouldReduceMotion? 0 : 0.4,
                            ease: [0.65, 0, 0.22, 1],
                        }}
                        className="movie-about-content"
                    >
                        <p>
                            {details.overview ||
                                "Movie information is currently unavailable."}
                        </p>
                    </motion.div>
                )}
            </AnimatePresence>

        </div>

            {showExplanations && (
                <Explanation explanation={movie.explanation} />
            )}

        </motion.article>
    );
}

export default memo(MovieCard);