import axios from "axios";


export function isCancelledRequest(error) {

    return (
        axios.isCancel(error) ||
        error?.code === "ERR_CANCELED"
    );

}


export function getApiError(error) {

    if (isCancelledRequest(error)) {
        return null;
    }

    const status = error?.response?.status ?? null;

    const createError = (type, title, message) => ({
        type,
        title,
        message,
        status,
    });


    // Rate limiting
    if (status === 429) {

        const header =
            error.response.headers?.["retry-after"];

        const seconds = Number(header);

        const retryAfter =
            header && Number.isFinite(seconds) && seconds >= 0
                ? Math.ceil(seconds)
                : 60;

        return {
            ...createError(
                "rate-limit",
                "Too many requests",
                "You've reached the request limit. Please try again shortly."
            ),
            retryAfter,
        };

    }


    // Offline
    if (
        !error?.response &&
        typeof navigator !== "undefined" &&
        navigator.onLine === false
    ) {

        return createError(
            "offline",
            "You're offline",
            "Check your internet connection and try again."
        );

    }


    // Request timeout
    if (
        error?.code === "ECONNABORTED" ||
        error?.code === "ETIMEDOUT"
    ) {

        return createError(
            "timeout",
            "Request timed out",
            "The request took too long. Please try again."
        );

    }


    // Network failure
    if (
        !error?.response &&
        error?.code === "ERR_NETWORK"
    ) {

        return createError(
            "network",
            "Connection unavailable",
            "Unable to connect to Noir. Please try again."
        );

    }


    switch (status) {

        case 404:

            return createError(
                "not-found",
                "Movie not found",
                "The requested movie could not be found."
            );


        case 422:

            return createError(
                "validation",
                "Invalid request",
                "Please check your selection and try again."
            );


        case 503:

            return createError(
                "unavailable",
                "Service temporarily unavailable",
                "Some movie information is temporarily unavailable."
            );


        default:

            if (status >= 500) {

                return createError(
                    "server",
                    "Something went wrong",
                    "We're unable to complete your request right now."
                );

            }

            return createError(
                "unknown",
                "Unable to complete request",
                "Please try again."
            );

    }

}