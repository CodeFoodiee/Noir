
import { useState } from "react";
import { Star, Film, ChevronDown } from "lucide-react";
import { motion } from "motion/react";

import Explanation from "./Explanation";


export default function MovieCard({
    movie,
    showScores,
    showExplanations,
    index,
}) {

    const [imageError, setImageError] = useState(false);

    const details = movie.details || {};

    return (
        <motion.article
            className="movie-card"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{
                duration: 0.5,
                delay: (index % 5) * 0.07,
            }}
        >

            <div className="movie-poster-wrapper">

                {details.poster && !imageError ? (
                    <img
                        className="movie-poster"
                        src={details.poster}
                        alt={`${movie.title} poster`}
                        loading="lazy"
                        onError={() => setImageError(true)}
                    />
                ) : (
                    <div className="movie-poster-placeholder">
                        <Film size={40} />
                        <span>{movie.title}</span>
                    </div>
                )}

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

            <details className="movie-about">

                <summary>
                    About
                    <ChevronDown size={14} />
                </summary>

                <p>
                    {details.overview ||
                        "Movie information is currently unavailable."}
                </p>

            </details>

            {showExplanations && (
                <Explanation explanation={movie.explanation} />
            )}

        </motion.article>
    );
}
