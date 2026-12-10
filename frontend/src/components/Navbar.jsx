
export default function Navbar({ page, onNavigate, onHome }) {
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
