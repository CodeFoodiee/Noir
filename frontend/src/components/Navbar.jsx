
export default function Navbar({ page, onNavigate, onHome, dockRef, children }) {
    return (
        <header className="navbar">
            <div className="navbar-inner container">

                <button
                    className="navbar-logo"
                    onClick={onHome}
                    aria-label="Return to Noir homepage"
                >
                    NOIR.
                </button>

                <div className="navbar-search-slot" ref={dockRef} aria-hidden="true" />

                {children}

                <nav className="navbar-links">

                    <button
                        className={`nav-link ${
                            page === "discover" ? "active" : ""
                        }`}
                        onClick={() => onNavigate("discover")}
                    >
                        Discover
                    </button>

                    <button
                        className={`nav-link ${
                            page === "about" ? "active" : ""
                        }`}
                        onClick={() => onNavigate("about")}
                    >
                        About
                    </button>

                </nav>

            </div>
        </header>
    );
}
