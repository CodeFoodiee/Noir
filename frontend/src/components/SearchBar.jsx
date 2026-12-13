
import { useEffect, useId, useRef, useState } from "react";

import {
    Search,
    ChevronDown,
    LoaderCircle,
    Film,
} from "lucide-react";

import { AnimatePresence, motion, useReducedMotion } from "motion/react";

import { searchMovies } from "../services/api";
import useDebounce from "../hooks/useDebounce";
import { getApiError } from "../utils/apiError";

export default function SearchBar({
    query,
    onQueryChange,
    onDiscover,
}) {
    const shouldReduceMotion = useReducedMotion();
    const [suggestions, setSuggestions] = useState([]);
    const [selectedMovie, setSelectedMovie] = useState(null);
    const [isOpen, setIsOpen] = useState(false);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const [activeIndex, setActiveIndex] = useState(-1);

    const searchRef = useRef(null);
    const inputRef = useRef(null);
    const navigationMode = useRef("mouse");
    const lastMousePosition = useRef(null);
    const listId = useId();

    const debouncedQuery = useDebounce(query, 300);

    const [dropdownLayout, setDropdownLayout] = useState({
    maxHeight: 340,
    direction: "down",
});

useEffect(() => {
    if (!isOpen) return;

    function updateDropdownLayout() {
        const wrapper = searchRef.current?.querySelector(
            ".search-input-wrapper"
        );

        if (!wrapper) return;

        const rect = wrapper.getBoundingClientRect();

        const viewport = window.visualViewport;
        const viewportTop = viewport?.offsetTop ?? 0;
        const viewportBottom =
            viewportTop + (viewport?.height ?? window.innerHeight);

        const spaceBelow = viewportBottom - rect.bottom - 20;
        const spaceAbove = rect.top - viewportTop - 20;

        const openUpward =
            spaceBelow < 220 && spaceAbove > spaceBelow;

        setDropdownLayout({
            direction: openUpward ? "up" : "down",
            maxHeight: Math.max(
                0,
                Math.min(
                    340,
                    openUpward ? spaceAbove : spaceBelow
                )
            ),
        });
    }

    updateDropdownLayout();

    window.addEventListener("resize", updateDropdownLayout);
    window.addEventListener("scroll", updateDropdownLayout);

    window.visualViewport?.addEventListener(
        "resize",
        updateDropdownLayout
    );

    window.visualViewport?.addEventListener(
        "scroll",
        updateDropdownLayout
    );

    return () => {
        window.removeEventListener("resize", updateDropdownLayout);
        window.removeEventListener("scroll", updateDropdownLayout);

        window.visualViewport?.removeEventListener(
            "resize",
            updateDropdownLayout
        );

        window.visualViewport?.removeEventListener(
            "scroll",
            updateDropdownLayout
        );
    };

}, [isOpen]);

// Smooth keyboard navigation inside suggestions
useEffect(() => {
    if (!isOpen || activeIndex < 0) return;

    const activeOption = document.getElementById(
        `${listId}-${activeIndex}`
    );

    const dropdown = searchRef.current?.querySelector(
        ".search-dropdown"
    );

    if (!activeOption || !dropdown) return;

    const optionRect = activeOption.getBoundingClientRect();
    const dropdownRect = dropdown.getBoundingClientRect();

    if (optionRect.bottom > dropdownRect.bottom) {
        dropdown.scrollBy({
            top: optionRect.bottom - dropdownRect.bottom + 8,
            behavior:shouldReduceMotion ? "instant" : "smooth",
        });
    } else if (optionRect.top < dropdownRect.top) {
        dropdown.scrollBy({
            top: optionRect.top - dropdownRect.top - 8,
            behavior:shouldReduceMotion ? "instant" : "smooth",
        });
    }

}, [activeIndex, isOpen, listId, shouldReduceMotion]);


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
            } catch (requestError) {
                if (!controller.signal.aborted) {
                    const apiError= getApiError(requestError);
                    setSuggestions([]);
                    setError(apiError?.message ?? "");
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

            navigationMode.current = "keyboard";

            setIsOpen(true);

            setActiveIndex(previous =>
                Math.min(previous + 1, suggestions.length - 1)
            );
        }

        if (event.key === "ArrowUp") {
            event.preventDefault();

            navigationMode.current = "keyboard";

            setActiveIndex(previous =>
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

            const movie = suggestions[activeIndex];

            selectMovie(movie);
            inputRef.current?.blur();
            onDiscover(movie);

            return;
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
        document.activeElement?.blur();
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
                        enterKeyHint="search"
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
    className={`search-dropdown ${
        dropdownLayout.direction === "up"
            ? "opens-upward"
            : ""
    }`}
    style={{
        maxHeight: dropdownLayout.maxHeight,
    }}
    initial={shouldReduceMotion? false:{
        opacity: 0,
        y: dropdownLayout.direction === "up" ? 8 : -8,
    }}
    animate={{ opacity: 1, y: 0 }}
    exit={{
        opacity: 0,
        y: dropdownLayout.direction === "up" ? 8 : -8,
    }}
    transition={{ duration:shouldReduceMotion? 0 : 0.2 }}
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
                                            onMouseMove={(event) => {
                                                const previous = lastMousePosition.current;

                                                const hasMoved =
                                                    !previous ||
                                                    previous.x !== event.clientX ||
                                                    previous.y !== event.clientY;

                                                if (!hasMoved) return;

                                                lastMousePosition.current = {
                                                    x: event.clientX,
                                                    y: event.clientY
                                                };

                                                navigationMode.current = "mouse";

                                                setActiveIndex(index);
                                            }}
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
