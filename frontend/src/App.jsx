
import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import { LoaderCircle, AlertCircle } from "lucide-react";

import Navbar from "./components/Navbar";
import SearchBar from "./components/SearchBar";
import Sidebar from "./components/Sidebar";
import HeroBanner from "./components/HeroBanner";
import MovieCard from "./components/MovieCard";
import Footer from "./components/Footer";

import { discoverMovie } from "./services/api";

import "./App.css";


export default function App() {

    // Navigation
    const [page, setPage] = useState("discover");

    // Movie search
    const [query, setQuery] = useState("");
    const [selectedMovie, setSelectedMovie] = useState(null);

    // User preferences
    const [topN, setTopN] = useState(5);
    const [showScores, setShowScores] = useState(false);
    const [showExplanations, setShowExplanations] = useState(true);

    // Discovery data
    const [discovery, setDiscovery] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const [retryCount, setRetryCount] = useState(0);

    const isDiscoveryMode = selectedMovie !== null;


    // Fetch recommendations when the movie
    // or recommendation count changes
    useEffect(() => {

        if (!selectedMovie) return;

        const controller = new AbortController();

        async function fetchRecommendations() {

            setLoading(true);
            setError("");

            try {

                const data = await discoverMovie(
                    selectedMovie.id,
                    topN,
                    true,
                    controller.signal
                );

                if (!controller.signal.aborted) {
                    setDiscovery(data);
                }

            } catch {

                if (!controller.signal.aborted) {
                    setError(
                        "Unable to load recommendations. Please try again."
                    );
                }

            } finally {

                if (!controller.signal.aborted) {
                    setLoading(false);
                }

            }

        }

        fetchRecommendations();

        return () => controller.abort();

    }, [selectedMovie, topN, retryCount]);


    // Return to the original homepage
    function goHome() {

        setPage("discover");
        setQuery("");
        setSelectedMovie(null);
        setDiscovery(null);
        setLoading(false);
        setError("");

        window.scrollTo({
            top: 0,
            behavior: "smooth",
        });

    }


    // Start movie discovery
    function handleDiscover(movie) {

        if (!movie) return;

        setPage("discover");
        setQuery(movie.title);

        if (selectedMovie?.id === movie.id) {

            if (error) {
                setRetryCount((previous) => previous + 1);
            }

        } else {

            setDiscovery(null);
            setError("");
            setLoading(true);
            setSelectedMovie(movie);

        }

        window.scrollTo({
            top: 0,
            behavior: "smooth",
        });

    }


    return (
        <div
            className={`noir-app ${
                isDiscoveryMode ? "discovery-active" : ""
            }`}
        >

            <Navbar
                page={page}
                onNavigate={setPage}
                onHome={goHome}
            />


            {page === "discover" ? (

                !isDiscoveryMode ? (

                    /* Original Homepage */

                    <main className="container">

                        <section className="landing">

                            <div className="search-heading">

                                <div className="search-eyebrow">
                                    A NEW WAY TO EXPERIENCE CINEMA
                                </div>

                                <h1 className="search-title">
                                    Find your next favourite.
                                </h1>

                                <p className="search-description">
                                    Discover extraordinary films inspired
                                    by the ones you love.
                                </p>

                            </div>

                            <SearchBar
                                query={query}
                                onQueryChange={setQuery}
                                onDiscover={handleDiscover}
                            />

                        </section>

                    </main>

                ) : (

                    /* Movie Discovery Interface */

                    <main className="discovery-layout">

                        <AnimatePresence>

                            <Sidebar
                                key="preferences"
                                topN={topN}
                                setTopN={setTopN}
                                showScores={showScores}
                                setShowScores={setShowScores}
                                showExplanations={showExplanations}
                                setShowExplanations={
                                    setShowExplanations
                                }
                            />

                        </AnimatePresence>


                        <motion.div
                            className="discovery-content"
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ duration: 0.8 }}
                        >

                            <div className="discovery-search">

                                <SearchBar
                                    query={query}
                                    onQueryChange={setQuery}
                                    onDiscover={handleDiscover}
                                />

                            </div>


                            {/* Initial loading state */}

                            {loading && !discovery && (

                                <div className="discovery-loading">

                                    <LoaderCircle
                                        size={34}
                                        className="search-spinner"
                                    />

                                    <h2>
                                        Discovering {selectedMovie.title}
                                    </h2>

                                    <p>
                                        Finding extraordinary films
                                        inspired by your selection.
                                    </p>

                                </div>

                            )}


                            {/* Error state */}

                            {error && (

                                <div className="discovery-error">

                                    <AlertCircle size={28} />

                                    <p>{error}</p>

                                    <button
                                        className="retry-button"
                                        onClick={() =>
                                            setRetryCount(
                                                (previous) => previous + 1
                                            )
                                        }
                                    >
                                        Try Again
                                    </button>

                                </div>

                            )}


                            {/* Movie results */}

                            {discovery && (

                                <>

                                    <HeroBanner
                                        key={discovery.selected_movie.id}
                                        movie={discovery.selected_movie}
                                    />


                                    <div className="recommendations-header">

                                        <div>

                                            <h2>More like this</h2>

                                            <p>
                                                Inspired by{" "}
                                                {discovery.selected_movie.title}
                                            </p>

                                        </div>

                                        <div className="recommendations-count">

                                            {loading && (
                                                <LoaderCircle
                                                    size={16}
                                                    className="search-spinner"
                                                />
                                            )}

                                            {discovery.total} films

                                        </div>

                                    </div>


                                    <div className="recommendations-grid">

                                        {discovery.recommendations.map(
                                            (movie, index) => (

                                                <MovieCard
                                                    key={`${discovery.selected_movie.id}-${movie.id}`}
                                                    movie={movie}
                                                    index={index}
                                                    showScores={showScores}
                                                    showExplanations={
                                                        showExplanations
                                                    }
                                                />

                                            )
                                        )}

                                    </div>

                                    {discovery.total === 0 && (
                                        <p className="empty-recommendations">
                                            No similar movies were found.
                                        </p>
                                    )}

                                </>

                            )}

                        </motion.div>

                    </main>

                )

            ) : (

                /* About Page */

                <main className="container">

                    <section className="about-page">

                        <h1>NOIR.</h1>

                        <p>
                            An intelligent movie discovery platform
                            powered by machine learning.
                        </p>

                    </section>

                </main>

            )}


            <Footer />

        </div>
    );
}
