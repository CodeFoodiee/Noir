
import axios from "axios";

const configuredApiUrl =
    import.meta.env.VITE_API_URL?.trim();

const apiBaseUrl =
    configuredApiUrl ||
    (import.meta.env.DEV
        ? "http://localhost:8000/api"
        : null);

if (!apiBaseUrl) {
    throw new Error(
        "NOIR: API URL has not been configured."
    );
}

const api = axios.create({

    baseURL: apiBaseUrl.replace(/\/+$/, ""),

    timeout: 60000,

    headers: {
        "Content-Type": "application/json",
    },

});


// Search movies
export async function searchMovies(query, signal) {
    const response = await api.get("/movies/search", {
        params: {
            q: query,
            limit: 10,
        },
        signal,
    });

    return response.data;
}


// Get movie details
export async function getMovieDetails(movieId, signal) {
    const response = await api.get(`/movies/${movieId}`,{ signal,});

    return response.data;
}


// Discover movies
export async function discoverMovie(
    movieId,
    topN = 5,
    includeExplanations = true,
    signal,
    includeSelectedDetails=true
) {
    const response = await api.get(`/discover/${movieId}`, {
        params: {
            top_n: topN,
            include_explanations: includeExplanations,
            include_selected_details: includeSelectedDetails,
        },
        signal,
    });

    return response.data;
}


// Check backend health
export async function checkHealth() {
    const response = await api.get("/health");

    return response.data;
}


export default api;
