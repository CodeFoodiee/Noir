# Noir — Frontend

The React and Vite frontend for Noir v2, a cinematic, explainable movie discovery platform. The interface communicates with FastAPI; the machine learning engine and TMDB credentials remain on the backend.

For complete setup and model documentation, see the [root README](../README.md).

## Stack

| Technology | Purpose |
|---|---|
| React | Component-based UI |
| Vite | Development server and production build |
| Motion | Cinematic transitions and microinteractions |
| Axios | REST API requests |
| Lucide React | Icons |
| ESLint | Static code checks |
| CSS | Noir theme and responsive layout |

## Local Development

Use Node.js and npm compatible with the Vite version in `package.json`. From the repository root, install the Python dependencies and configure the TMDB token as described in the root README, then start FastAPI:

```bash
python -m uvicorn backend.main:app --reload
```

In another terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173. The default API base URL is `http://localhost:8000/api`.

### Environment Configuration

For a different API server, create `frontend/.env.local`:

```dotenv
VITE_API_URL=http://localhost:8000/api
```

Restart Vite after modifying environment variables. Values prefixed with `VITE_` are exposed to browser code. Never store a TMDB token or other private credentials there. The backend CORS configuration must permit the actual frontend origin.

## Frontend Structure

```text
frontend/
├── public/
│   ├── noir.svg
│   └── tmdb-logo.svg
├── src/
│   ├── components/
│   │   ├── About.jsx
│   │   ├── Explanation.jsx
│   │   ├── Footer.jsx
│   │   ├── HeroBanner.jsx
│   │   ├── MovieCard.jsx
│   │   ├── Navbar.jsx
│   │   ├── SearchBar.jsx
│   │   └── Sidebar.jsx
│   ├── hooks/
│   │   └── useDebounce.js
│   ├── services/
│   │   └── api.js
│   ├── styles/
│   │   ├── about.css
│   │   ├── animations.css
│   │   └── global.css
│   ├── App.css
│   ├── App.jsx
│   └── main.jsx
├── .gitignore
├── eslint.config.js
├── index.html
├── package-lock.json
├── package.json
├── README.md
└── vite.config.js
```

## Component Responsibilities

| Component | Responsibility |
|---|---|
| `App.jsx` | Navigation, discovery state, preferences, API integration and layout transitions |
| `Navbar.jsx` | Persistent navigation and search docking position |
| `SearchBar.jsx` | Live suggestions, keyboard interaction and movie selection |
| `Sidebar.jsx` | Recommendation count and display preferences |
| `HeroBanner.jsx` | Selected movie artwork and metadata |
| `MovieCard.jsx` | Recommended movie details and poster fallback |
| `Explanation.jsx` | Shared metadata explanations |
| `About.jsx` | Project information, ML workflow and TMDB attribution |
| `Footer.jsx` | Application footer |
| `useDebounce.js` | Debounced search input |
| `api.js` | Centralized Axios API client |

## Design and Interaction

Noir uses a dark cinematic theme with gold accents. The primary discovery layout transition is 1,500 ms in both directions, with a persistent search component that moves between the homepage and the header. The intended experience keeps the logo and header stationary while revealing the preferences and movie results.

The recommendation count can be adjusted to 5, 10, 15 or 20. Similarity scores and explanation visibility are controlled in the frontend. Movie data comes from FastAPI, with loading and error states for asynchronous requests.

The current responsive layout is subject to further mobile and accessibility testing.

## Available Commands

Run these inside `frontend/`:

| Command | Purpose |
|---|---|
| `npm ci` | Install dependencies from the lockfile |
| `npm run dev` | Start the Vite development server |
| `npm run lint` | Run ESLint |
| `npm run build` | Generate the production frontend in `dist/` |
| `npm run preview` | Preview the production build locally |

The preview server is for local verification, not a production hosting solution.

## Verification

Before committing frontend changes:

```bash
npm run lint
npm run build
```

With both servers running, manually check movie search, discovery, all preference controls, loading/error states, forward/reverse animation, About navigation and mobile layout. The backend's 36 passing tests do not replace frontend browser testing.

For production deployment, configure the public API URL at build time and set the backend CORS allowlist appropriately. Deployment configuration is still pending.

## Attribution

Movie metadata and imagery are provided by TMDB.

This product uses the TMDB API but is not endorsed or certified by TMDB.
