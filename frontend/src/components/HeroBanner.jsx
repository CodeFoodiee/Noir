
import { Star, CalendarDays, Clock, ExternalLink } from "lucide-react";
import { motion, useReducedMotion } from "motion/react";
import { memo } from "react";

function HeroBanner({ movie , loading=false }) {

const shouldReduceMotion = useReducedMotion();

if (!movie) return null;

    const details = movie.details || {};

    const year = details.release_date?.slice(0, 4);

    const runtime = details.runtime
        ? `${Math.floor(details.runtime / 60)}h ${details.runtime % 60}m`
        : null;

    return (
        <motion.section
            className="noir-hero"
            initial={shouldReduceMotion? false : { opacity: 0, y: 25 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{
                duration:shouldReduceMotion? 0 : 0.8,
                ease: [0.22, 1, 0.36, 1],
            }}
        >

            {details.backdrop && (
                <img
                    className="hero-backdrop"
                    src={details.backdrop}
                    alt=""
                    loading="eager"
                    fetchPriority="high"
                    decoding="async"
                />
            )}

            <div className="hero-overlay" />

            <div className="hero-content">

                <div className="hero-label">
                    YOUR SELECTED FILM
                </div>

                <h1 className="hero-title">
                    {movie.title}
                </h1>

                <div className="hero-metadata">

                    {details.rating != null && (
                        <span className="hero-rating">
                            <Star size={17} fill="currentColor" />
                            {details.rating.toFixed(1)}/10
                        </span>
                    )}

                    {year && (
                        <span>
                            <CalendarDays size={16} />
                            {year}
                        </span>
                    )}

                    {runtime && (
                        <span>
                            <Clock size={16} />
                            {runtime}
                        </span>
                    )}

                </div>

                <div className="hero-genres">
                    {details.genres?.map((genre) => (
                        <span key={genre} className="hero-genre">
                            {genre}
                        </span>
                    ))}
                </div>

                {/*Hero skeleton*/}

                {loading ? (

                <div
                    className="hero-skeleton"
                    role="status"
                    aria-label="Loading movie information"
                >

                    <div className="hero-skeleton-metadata skeleton-shimmer" />

                    <div className="hero-skeleton-line skeleton-shimmer" />

                    <div className="hero-skeleton-line skeleton-shimmer" />

                    <div className="hero-skeleton-line short skeleton-shimmer" />

                </div>

            ) : (

                <p className="hero-overview">
                    {details.overview ||
                        "Movie information is temporarily unavailable."}
                </p>

            )}

                <a
                    href={`https://www.themoviedb.org/movie/${movie.id}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="hero-link"
                >
                    Explore Movie
                    <ExternalLink size={15} />
                </a>

            </div>

        </motion.section>
    );
}

export default memo(HeroBanner);