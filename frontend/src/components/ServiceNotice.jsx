import { CloudOff, RefreshCw } from "lucide-react";
import { motion } from "motion/react";


export default function ServiceNotice({
    missing,
    total,
    recovering,
    onRetry
}) {

    if (!missing) return null;

    const allUnavailable = missing === total;

    return (

        <motion.div
            className="service-notice"
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4 }}
        >

            <CloudOff size={22} />

            <div
                className="service-notice-content"
                role="status"
            >

                <h3>
                    {allUnavailable
                        ? "Movie details unavailable"
                        : "Some movie details unavailable"}
                </h3>

                <p>
                    {allUnavailable
                        ? "Movie information is temporarily unavailable. You can still explore your recommendations."
                        : `Additional information for ${missing} of ${total} films is temporarily unavailable.`}
                </p>

            </div>

            <button
                type="button"
                className="metadata-retry-button"
                disabled={recovering}
                onClick={onRetry}
            >

                <RefreshCw
                    size={15}
                    className={recovering ? "search-spinner" : ""}
                />

                {recovering
                    ? "Recovering..."
                    : "Retry details"}

            </button>

        </motion.div>

    );

}