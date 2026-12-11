
import { useEffect, useLayoutEffect, useRef, useState } from "react";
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
import "./styles/animations.css";
import About from "./components/About.jsx";
import "./styles/responsive.css";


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


    // The form stays mounted in a single fixed layer. Empty slots define
    // its exact home and header geometry without cloning or reparenting it.
    const homeSlot = useRef(null);
    const dockSlot = useRef(null);
    const searchLayer = useRef(null);
    const previousMode = useRef(null);
    const flight = useRef(null);
    const flightEnd = useRef(0);
    const docked = isDiscoveryMode;

    useLayoutEffect(() => {
        const layer = searchLayer.current;
        const target = docked ? dockSlot.current : homeSlot.current;
        if (!layer || !target || page !== "discover") {
            flight.current?.cancel();
            flight.current = null;
            previousMode.current = null;
            return;
        }

        const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        const modeChanged = previousMode.current !== null &&
            previousMode.current !== docked;
        previousMode.current = docked;
        const geometry = (rect) => ({
            left: `${rect.left}px`,
            top: `${rect.top}px`,
            width: `${rect.width}px`,
        });
        let lastTarget = null;

        function place(duration = 0) {
            const end = target.getBoundingClientRect();
            if (!end.width) return;
            const next = geometry(end);
            if (lastTarget && Object.keys(next).every(k => next[k] === lastTarget[k])) return;
            lastTarget = next;
            const start = geometry(layer.getBoundingClientRect());
            flight.current?.cancel();
            flight.current = null;
            Object.assign(layer.style, next);
            layer.style.visibility = "visible";
            if (duration > 0 && !reduced) {
                const animation = layer.animate([start, next], {
                    duration,
                    easing: "cubic-bezier(0.65, 0, 0.22, 1)",
                });
                flight.current = animation;
                animation.onfinish = () => {
                    if (flight.current === animation) flight.current = null;
                };
            }
        }

        flightEnd.current = modeChanged && !reduced ? performance.now() + 1500 : 0;
        place(modeChanged ? 1500 : 0);
        const update = () => place(Math.max(0, flightEnd.current - performance.now()));
        const observer = new ResizeObserver(update);
        observer.observe(target);
        if (target.parentElement) observer.observe(target.parentElement);
        window.addEventListener("resize", update);
        window.addEventListener("scroll", update, { passive: true });
        return () => {
            observer.disconnect();
            window.removeEventListener("resize", update);
            window.removeEventListener("scroll", update);
        };
    }, [docked, page]);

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
            behavior: "instant",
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
            behavior: "instant",
        });

    }


    return (
        <div className={`noir-app ${isDiscoveryMode && page === "discover" ? "discovery-active" : ""}`}>
            <Navbar page={page} onNavigate={setPage} onHome={goHome} dockRef={dockSlot} />

            <main className="container persistent-home" hidden={page !== "discover"}
                inert={isDiscoveryMode || page !== "discover"}>
                <section className="landing">
                    <div className="search-heading">
                        <div className="search-eyebrow">A NEW WAY TO EXPERIENCE CINEMA</div>
                        <h1 className="search-title">Find your next favourite.</h1>
                        <p className="search-description">Discover extraordinary films inspired by the ones you love.</p>
                    </div>
                    <div className="home-search-slot" ref={homeSlot} aria-hidden="true" />
                </section>
            </main>

            <AnimatePresence>
                {page === "discover" && isDiscoveryMode && (
                    <motion.main
                        key="discovery"
                        className="discovery-layout"
                        initial={{ opacity: 1 }}
                        animate={{ opacity: 1 }}
                        exit={{ opacity: 0 }}
                        transition={{ duration: 1.5, ease: [0.65, 0, 0.22, 1] }}
                    >

                        <AnimatePresence propagate>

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
                            transition={{ duration: 1.5, ease: [0.65, 0, 0.22, 1] }}
                        >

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

                    </motion.main>
                )}
            </AnimatePresence>

            {page === "about" && (
                <main className="container">
                    <About />
                </main>
            )}

            <div ref={searchLayer} className="persistent-search" hidden={page !== "discover"}>
                <SearchBar query={query} onQueryChange={setQuery} onDiscover={handleDiscover} />
            </div>
            <Footer />
        </div>
    );
}
