
import { useEffect, useLayoutEffect, useRef, useState, useMemo,useSyncExternalStore, lazy, Suspense } from "react";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import { useLocation, useNavigate } from "react-router";
import { LoaderCircle, AlertCircle } from "lucide-react";

import Navbar from "./components/Navbar";
import Sidebar from "./components/Sidebar";
import HeroBanner from "./components/HeroBanner";
import MovieCard from "./components/MovieCard";
import SearchBar from "./components/SearchBar";
import Footer from "./components/Footer";

import { discoverMovie , getMovieDetails } from "./services/api";

import "./App.css";
import "./styles/animations.css";
import "./styles/responsive.css";
import useDebounce from "./hooks/useDebounce";
import { getApiError } from "./utils/apiError";
import useRetryCountdown from "./hooks/useRetryCountdown";
import useNetworkStatus from "./hooks/useNetworkStatus";
import NetworkStatus from "./components/NetworkStatus";
import ServiceNotice from "./components/ServiceNotice";

const About = lazy(() => import("./components/About.jsx"));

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

export default function App() {

    const navigate = useNavigate()
    const location = useLocation()

    const shouldReduceMotion = useReducedMotion();

    const isMobile = useSyncExternalStore(
    subscribeToMobile,
    getMobileSnapshot
    );

    // Navigation

    const page = location.pathname === "/about"
        ? "about"
        : "discover";

    const isOnline = useNetworkStatus();

    // Reset scroll position when navigating between pages
    useLayoutEffect(() => {
        window.scrollTo({
            top: 0,
            left: 0,
            behavior: "instant",
        });
    }, [location.pathname]);

    // Movie search
    const [query, setQuery] = useState("");
    const [selectedMovie, setSelectedMovie] = useState(null);

    // User preferences
    const [topN, setTopN] = useState(5);
    const debouncedTopN = useDebounce(topN, 300);
    const [showScores, setShowScores] = useState(false);
    const [showExplanations, setShowExplanations] = useState(true);

    // Discovery data
    const [discovery, setDiscovery] = useState(null);
    const [heroDetails, setHeroDetails] = useState(null);
    const [heroLoading, setHeroLoading] = useState(false);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const [retryCount, setRetryCount] = useState(0);
    const [retryUntil, setRetryUntil] = useState(0);
    const retryRemaining = useRetryCountdown(retryUntil);

    const isDiscoveryMode = selectedMovie !== null;
    const heroMovie = useMemo(() => {

    if (!selectedMovie) return null;

    return {
        ...selectedMovie,

        title: discovery?.selected_movie?.id === selectedMovie.id
        ? discovery.selected_movie.title
        : selectedMovie.title,

        details: heroDetails?.id === selectedMovie.id
            ? heroDetails
            : null,
    };

}, [selectedMovie, heroDetails, discovery]);

    const missingMetadataCount = useMemo(() => {

        return discovery?.recommendations.filter(
            movie => !movie.details
        ).length ?? 0;

    }, [discovery]);

    const [recoveringMetadata, setRecoveringMetadata] = useState(false);


    // The form stays mounted in a single fixed layer. Empty slots define its exact home, desktop header and mobile dock geometry without cloning or reparenting it.
    const homeSlot = useRef(null);
    const dockSlot = useRef(null);
    const mobileDockSlot = useRef(null);
    const searchLayer = useRef(null);
    const previousMode = useRef(null);
    const flight = useRef(null);
    const flightEnd = useRef(0);
    const metadataRecovery = useRef(null);
    const [lastDiscoveryPath, setLastDiscoveryPath] = useState("/");
    const [previousLocationKey, setPreviousLocationKey] = useState(null);

    const docked = isDiscoveryMode;


const path = location.pathname;
const routeMatch = path.match(/^\/discover\/(\d+)\/?$/);
const movieId = routeMatch ? Number(routeMatch[1]) : null;

const invalidPath =
    path !== "/" &&
    path !== "/about" &&
    (
        !movieId ||
        movieId > 2147483647
    );

useEffect(() => {
    if (invalidPath) {
        navigate("/", { replace: true });
    }
}, [invalidPath, navigate]);

if (previousLocationKey !== location.key) {

    setPreviousLocationKey(location.key);

    if (!invalidPath && path !== "/about") {

        setLastDiscoveryPath(path);

        if (path === "/") {

            setQuery("");
            setSelectedMovie(null);
            setDiscovery(null);
            setHeroDetails(null);
            setHeroLoading(false);
            setLoading(false);
            setError(null);
            setRecoveringMetadata(false);

        } else if (selectedMovie?.id !== movieId) {

            const historyMovie = location.state?.movie;

            const movie = {
                id: movieId,
                title: historyMovie?.id === movieId
                    ? historyMovie.title
                    : `Movie ${movieId}`
            };

            const isCoolingDown = retryRemaining > 0;

            setQuery(movie.title);
            setSelectedMovie(movie);
            setDiscovery(null);
            setHeroDetails(null);
            setHeroLoading(true);
            setLoading(!isCoolingDown);
            setRecoveringMetadata(false);

            setError(isCoolingDown ? {
                type: "rate-limit",
                title: "Too many requests",
                message: "Please wait before trying again."
            } : null);

        }

    }

}

// Cancel metadata recovery when the selected movie changes
// or the application unmounts.
useLayoutEffect(() => {
    return () => {
        metadataRecovery.current?.abort();
        metadataRecovery.current = null;
    };
}, [selectedMovie]);


// Search bar positioning and animation
    useLayoutEffect(() => {
        const layer = searchLayer.current;
        const mobileMedia = window.matchMedia("(max-width: 768px)");
        const getTarget = () => docked
            ? (mobileMedia.matches ? mobileDockSlot.current : dockSlot.current)
            : homeSlot.current;
        if (!layer || !getTarget() || page !== "discover") {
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
            const target = getTarget();
            if (!target) return;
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
        for (const target of [homeSlot.current, dockSlot.current, mobileDockSlot.current]) {
            if (!target) continue;
            observer.observe(target);
            if (target.parentElement) observer.observe(target.parentElement);
        }
        mobileMedia.addEventListener("change", update);
        window.addEventListener("resize", update);
        window.addEventListener("scroll", update, { passive: true });
        return () => {
            observer.disconnect();
            mobileMedia.removeEventListener("change", update);
            window.removeEventListener("resize", update);
            window.removeEventListener("scroll", update);
        };
    }, [docked, page]);

    // Fetch selected movie metadata independently

useEffect(() => {

    if (!selectedMovie) return;

    const controller = new AbortController();

    async function fetchHero() {

        setHeroLoading(true);
        setHeroDetails(null);

        try {

            const details = await getMovieDetails(
                selectedMovie.id,
                controller.signal
            );

            if (!controller.signal.aborted) {
                setHeroDetails(details);
            }

        } catch {

            if (!controller.signal.aborted) {
                setHeroDetails(null);
            }

        } finally {

            if (!controller.signal.aborted) {
                setHeroLoading(false);
            }

        }

    }

    fetchHero();

    return () => controller.abort();

}, [selectedMovie, retryCount]);

    // Fetch recommendations when the movie or recommendation count changes

    useEffect(() => {

        if (!selectedMovie) return;
        if (retryUntil > Date.now()) return;
        const controller = new AbortController();
        async function fetchRecommendations() {

            setLoading(true);
            setError(null);

            try {

                const data = await discoverMovie(
                    selectedMovie.id,
                    debouncedTopN,
                    true,
                    controller.signal,
                    false
                );

                if (!controller.signal.aborted) {
                    setDiscovery(data);

                    setQuery(previous =>
                    previous === `Movie ${selectedMovie.id}`
                        ? data.selected_movie.title
                        : previous
                );

                }

            } catch(requestError) {

                if (!controller.signal.aborted) {
                    const apiError = getApiError(requestError);
                    setError(apiError);

                    if(apiError?.type === "rate-limit"){
                        setRetryUntil(
                            Date.now() + apiError.retryAfter * 1000
                        );
                    }
                }

            } finally {

                if (!controller.signal.aborted) {
                    setLoading(false);
                }

            }

        }

        fetchRecommendations();

        return () => controller.abort();

    }, [selectedMovie, debouncedTopN, retryCount, retryUntil]);

async function retryMissingMetadata() {

    if (!discovery || metadataRecovery.current) return;

    const missingMovies = discovery.recommendations.filter(
        movie => !movie.details
    );

    if (!missingMovies.length) return;

    const controller = new AbortController();

    metadataRecovery.current = controller;

    const originalDiscovery = discovery;

    setRecoveringMetadata(true);

    try {

        const recovered = new Map();

        for (const movie of missingMovies) {

            if (controller.signal.aborted) break;

            try {

                const details = await getMovieDetails(
                    movie.id,
                    controller.signal
                );

                if (details) {
                    recovered.set(movie.id, details);
                }

            } catch (requestError) {

                const apiError = getApiError(requestError);

                if (
                    controller.signal.aborted ||
                    apiError?.type === "rate-limit" ||
                    apiError?.type === "offline" ||
                    apiError?.type === "network"
                ) {
                    break;
                }

            }

        }

        if (!controller.signal.aborted) {

            setDiscovery(previous => {

                if (previous !== originalDiscovery) {
                    return previous;
                }

                return {
                    ...previous,

                    recommendations:
                        previous.recommendations.map(movie => {

                            if (!recovered.has(movie.id)) {
                                return movie;
                            }

                            return {
                                ...movie,
                                details: recovered.get(movie.id)
                            };

                        })
                };

            });

        }

    } finally {

        if (metadataRecovery.current === controller) {

            metadataRecovery.current = null;

            setRecoveringMetadata(false);

        }

    }

}

    // Return to the original homepage

    function goHome() {

        if (location.pathname !== "/") {
            navigate("/");
        } else {
            setQuery("");
        }

        window.scrollTo({
            top: 0,
            behavior: "instant"
        });

    }

 // handle navigation

function handleNavigate(nextPage) {

    const targetPath = nextPage === "about"
        ? "/about"
        : lastDiscoveryPath;

    if (location.pathname !== targetPath) {

        navigate(targetPath, {
            state: nextPage === "discover" && selectedMovie
                ? { movie: selectedMovie }
                : null
        });

    }

}

    // Start movie discovery

    function handleDiscover(movie) {

        if (!movie) return;
        if (retryUntil > Date.now()) return;

        const moviePath = `/discover/${movie.id}`;

        if (location.pathname === moviePath) {

            setQuery(movie.title);

            if (error) {
                setRetryCount(previous => previous + 1);
            }

            return;
        }

        navigate(moviePath, {
            state: {
                movie: {
                    id: movie.id,
                    title: movie.title
                }
            }
        });

    }

    return (
        <div className={`noir-app ${isDiscoveryMode && page === "discover" ? "discovery-active" : ""}`}>

              <Navbar
                    page={page}
                    onNavigate={handleNavigate}
                    onHome={goHome}
                    dockRef={dockSlot}
                     >
                    <div
                    ref={searchLayer}
                    className="persistent-search"
                    hidden={page !== "discover"}
                    >
                    <SearchBar
                        query={query}
                        onQueryChange={setQuery}
                        onDiscover={handleDiscover}
                    />
                </div>
            </Navbar>

            <div className="mobile-search-dock" aria-hidden="true">
                <div className="mobile-search-slot" ref={mobileDockSlot} />
            </div>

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
                                initial={
                                    shouldReduceMotion
                                        ? false
                                        : isMobile
                                            ? { opacity: 0, y: 20 }
                                            : { opacity: 1 }
                                }
                                animate={
                                    isMobile
                                        ? { opacity: 1, y: 0 }
                                        : { opacity: 1 }
                                }
                                exit={
                                    isMobile && !shouldReduceMotion
                                        ? { opacity: 0, y: 20 }
                                        : { opacity: 0 }
                                }
                                transition={{
                                    duration: shouldReduceMotion ? 0 : 1.5,
                                    ease: [0.65, 0, 0.22, 1],
                                }}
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
                                initial={
                                    shouldReduceMotion || isMobile
                                        ? false
                                        : { opacity: 0, y: 20 }
                                }
                                animate={{ opacity: 1, y: 0 }}
                                transition={{
                                    duration: shouldReduceMotion || isMobile ? 0 : 1.5,
                                    ease: [0.65, 0, 0.22, 1],
                                }}
                            >

                         {/* Progressive hero loading */}

                        {heroMovie && (

                            <HeroBanner
                                key={heroMovie.id}
                                movie={heroMovie}
                                loading={heroLoading}
                            />

                        )}


             {/* Error state */}

                {error && (

                    <div
                        className="discovery-error"
                        role="alert"
                    >

                        <AlertCircle size={32} />

                        <h3>{error.title}</h3>

                        <p>{error.message}</p>

                    {error.type === "rate-limit" &&
                        retryRemaining > 0 && (

                            <div
                                className="retry-countdown"
                                role="timer"
                            >
                                {String(
                                    Math.floor(retryRemaining / 60)
                                ).padStart(2, "0")}

                                :

                                {String(
                                    retryRemaining % 60
                                ).padStart(2, "0")}
                            </div>

                    )}

                        <button
                            type="button"
                            className="retry-button"
                            disabled={retryRemaining > 0}
                            onClick={() => {

                                if (retryUntil > Date.now()) return;

                                setRetryUntil(0);

                                setRetryCount(
                                    previous => previous + 1
                                );

                            }}
                            >
                            {retryRemaining > 0
                                ? `Retry in ${retryRemaining}s`
                                : "Try Again"}
                        </button>

                    </div>

                )}


                            {/* Recommendation skeletons */}

                            {loading && !discovery && !error && (

                                <section aria-busy="true">

                                    <div className="recommendations-header">

                                        <div>
                                            <h2>More like this</h2>

                                            <p>
                                                Inspired by {selectedMovie.title}
                                            </p>
                                        </div>

                                        <div
                                            className="recommendations-count"
                                            role="status"
                                        >
                                            <LoaderCircle
                                                size={16}
                                                className="search-spinner"
                                            />

                                            Discovering...
                                        </div>

                                    </div>

                                    <div
                                        className="recommendations-grid"
                                        aria-hidden="true"
                                    >

                                        {Array.from({
                                            length: Math.min(debouncedTopN, 10)
                                        }).map((_, index) => (

                                            <div
                                                className="movie-skeleton"
                                                key={index}
                                            >

                                                <div className="skeleton-poster skeleton-shimmer" />

                                                <div className="skeleton-title skeleton-shimmer" />

                                                <div className="skeleton-metadata skeleton-shimmer" />

                                                <div className="skeleton-about skeleton-shimmer" />

                                                <div className="skeleton-explanation skeleton-shimmer" />

                                            </div>

                                        ))}

                                    </div>

                                </section>

                            )}

                            {/* Movie results */}

                            {discovery && (

                                <> <ServiceNotice
                                    missing={missingMetadataCount}
                                    total={discovery.total}
                                    recovering={recoveringMetadata}
                                    onRetry={retryMissingMetadata}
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
                    <Suspense
                    fallback={
                        <div className="discovery-loading">
                            <LoaderCircle
                                size={28}
                                className="search-spinner"
                            />
                        </div>
                    }
                >
                    <About />
                </Suspense>
                </main>
            )}

            <Footer />
            <NetworkStatus isOnline={isOnline} />
        </div>
    );

}
