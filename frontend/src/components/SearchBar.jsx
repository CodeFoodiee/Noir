
import { useEffect, useId, useRef, useState } from "react";

import {
    Search,
    ChevronDown,
    LoaderCircle,
    Film,
} from "lucide-react";

import { AnimatePresence, motion } from "motion/react";

import { searchMovies } from "../services/api";
import useDebounce from "../hooks/useDebounce";


export default function SearchBar({
    query,
    onQueryChange,
    onDiscover,
}) {
    const [suggestions, setSuggestions] = useState([]);
    const [selectedMovie, setSelectedMovie] = useState(null);
    const [isOpen, setIsOpen] = useState(false);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const [activeIndex, setActiveIndex] = useState(-1);

    const searchRef = useRef(null);
    const inputRef = useRef(null);
    const listId = useId();

    const debouncedQuery = useDebounce(query, 300);


    // Retrieve movie suggestions
    useEffect(() => {
        if (
            !debouncedQuery.trim() ||
            debouncedQuery !== query ||
            selectedMovie?.title === query
        ) {
            return;
        }

        const controller = new AbortController();

        async function fetchSuggestions() {
            setLoading(true);
            setError("");

            try {
                const data = await searchMovies(
                    debouncedQuery,
                    controller.signal
                );

                if (!controller.signal.aborted) {
                    setSuggestions(data.movies);
                    setActiveIndex(-1);
                }
            } catch {
                if (!controller.signal.aborted) {
                    setSuggestions([]);
                    setError("Unable to load movies. Please try again.");
                }
            } finally {
                if (!controller.signal.aborted) {
                    setLoading(false);
                }
            }
        }

        fetchSuggestions();

        return () => controller.abort();
    }, [debouncedQuery, query, selectedMovie]);


    // Close dropdown on outside click
    useEffect(() => {
        function handleOutsideClick(event) {
            if (!searchRef.current?.contains(event.target)) {
                setIsOpen(false);
            }
        }

        document.addEventListener("mousedown", handleOutsideClick);

        return () => {
            document.removeEventListener(
                "mousedown",
                handleOutsideClick
            );
        };
    }, []);


    // Select a movie
    function selectMovie(movie) {
        setSelectedMovie(movie);
        onQueryChange(movie.title);
        setIsOpen(false);
        setLoading(false);
        setError("");
        setActiveIndex(-1);
    }


    function handleQueryChange(event) {
        setSelectedMovie(null);
        setSuggestions([]);
        setError("");
        setLoading(false);
        setActiveIndex(-1);
        setIsOpen(true);

        onQueryChange(event.target.value);
    }


    // Keyboard navigation
    function handleKeyDown(event) {
        if (event.key === "ArrowDown") {
            event.preventDefault();
            setIsOpen(true);

            setActiveIndex((previous) =>
                Math.min(previous + 1, suggestions.length - 1)
            );
        }

        if (event.key === "ArrowUp") {
            event.preventDefault();

            setActiveIndex((previous) =>
                Math.max(previous - 1, 0)
            );
        }

        if (
            event.key === "Enter" &&
            isOpen &&
            activeIndex >= 0 &&
            suggestions[activeIndex]
        ) {
            event.preventDefault();
            selectMovie(suggestions[activeIndex]);
        }

        if (event.key === "Escape") {
            setIsOpen(false);
        }
    }


    function handleSubmit(event) {
        event.preventDefault();

        if (
            !selectedMovie ||
            selectedMovie.title !== query
        ) {
            if (query.trim()) {
                setIsOpen(true);
            }

            return;
        }

        setIsOpen(false);
        onDiscover(selectedMovie);
    }


    const showDropdown = isOpen && Boolean(query.trim());

    const isSearching =
        loading || query !== debouncedQuery;


    return (
        <form
            className="movie-search"
            onSubmit={handleSubmit}
        >
            <div className="search-container" ref={searchRef}>

                <div className="search-input-wrapper"
                onClick={() => inputRef.current?.focus()}
                >

                    <Search
                        size={19}
                        className="search-icon"
                    />

                    <input
                        ref={inputRef}
                        type="text"
                        value={query}
                        onChange={handleQueryChange}
                        onKeyDown={handleKeyDown}
                        onFocus={() => {
                            if (query && selectedMovie?.title !== query) {
                                setIsOpen(true);
                            }
                        }}
                        placeholder="Search for your favourite movie..."
                        autoComplete="off"
                        role="combobox"
                        aria-label="Search for a movie"
                        aria-autocomplete="list"
                        aria-expanded={showDropdown}
                        aria-controls={listId}
                        aria-activedescendant={
                            showDropdown && activeIndex >= 0
                                ? `${listId}-${activeIndex}`
                                : undefined
                        }
                    />

                    {isSearching && showDropdown ? (
                        <LoaderCircle
                            size={18}
                            className="search-spinner"
                        />
                    ) : (
                        <ChevronDown
                            size={17}
                            className={`search-chevron ${
                                showDropdown ? "rotated" : ""
                            }`}
                        />
                    )}

                </div>


                <AnimatePresence>
                    {showDropdown && (
                        <motion.div
                            className="search-dropdown"
                            initial={{ opacity: 0, y: -8 }}
                            animate={{ opacity: 1, y: 0 }}
                            exit={{ opacity: 0, y: -8 }}
                            transition={{ duration: 0.2 }}
                        >
                            <div id={listId} role="listbox">

                                {isSearching ? (
                                    <div className="search-message" role="status">
                                        Searching movies...
                                    </div>
                                ) : error ? (
                                    <div className="search-message" role="status">
                                        {error}
                                    </div>
                                ) : suggestions.length === 0 ? (
                                    <div className="search-message" role="status">
                                        No movies found.
                                    </div>
                                ) : (
                                    suggestions.map((movie, index) => (
                                        <div
                                            key={movie.id}
                                            id={`${listId}-${index}`}
                                            role="option"
                                            aria-selected={
                                                activeIndex === index
                                            }
                                            className={`search-option ${
                                                activeIndex === index
                                                    ? "highlighted"
                                                    : ""
                                            }`}
                                            onMouseEnter={() =>
                                                setActiveIndex(index)
                                            }
                                            onMouseDown={(event) =>
                                                event.preventDefault()
                                            }
                                            onClick={() =>
                                                selectMovie(movie)
                                            }
                                        >
                                            <Film size={17} />
                                            <span>{movie.title}</span>
                                        </div>
                                    ))
                                )}

                            </div>
                        </motion.div>
                    )}
                </AnimatePresence>

            </div>

            <button
                type="submit"
                className="discover-button"
            >
                Discover
            </button>

        </form>
    );
}
