import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv } from "vite";
import process from "node:process";

export default defineConfig(({ mode, command }) => {

    const env = loadEnv(mode, process.cwd(), "VITE_");

    const apiUrl = env.VITE_API_URL?.trim();

    if (command === "build" && !apiUrl) {
        throw new Error(
            "NOIR: VITE_API_URL must be configured before building."
        );
    }

    if (apiUrl) {

        let url;

        try {
            url = new URL(apiUrl);
        } catch {
            throw new Error(
                "NOIR: VITE_API_URL must be a valid absolute URL."
            );
        }

        const isLocal = [
            "localhost",
            "127.0.0.1",
            "[::1]"
        ].includes(url.hostname);

        if (
            url.protocol !== "https:" &&
            !(isLocal && url.protocol === "http:")
        ) {
            throw new Error(
                "NOIR: Non-local API connections must use HTTPS."
            );
        }

        if (
            url.pathname.replace(/\/+$/, "") !== "/api" ||
            url.search ||
            url.hash ||
            url.username ||
            url.password
        ) {
            throw new Error(
                "NOIR: VITE_API_URL must point to the /api base endpoint."
            );
        }

    }

    const apiOrigin = apiUrl
        ? new URL(apiUrl).origin
        : "http://localhost:8000";

    const contentSecurityPolicy = [
        "default-src 'self'",
        "script-src 'self'",
        "style-src 'self' 'unsafe-inline'",
        "img-src 'self' data: https://image.tmdb.org",
        "font-src 'self' data:",
        `connect-src 'self' ${apiOrigin}`,
        "object-src 'none'",
        "frame-src 'none'",
        "frame-ancestors 'none'",
        "base-uri 'self'",
        "form-action 'self'",
    ].join("; ");

    const securityHeaders = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy":
        "camera=(), microphone=(), geolocation=()",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Content-Security-Policy": contentSecurityPolicy,
    };

    return {
        devtools: false,
        plugins: [react()],

        preview: {
            headers: securityHeaders,
        },
    };

});