import { useEffect, useState } from "react";


export default function useRetryCountdown(retryUntil) {

    const [remaining, setRemaining] = useState(0);

    useEffect(() => {

        function updateCountdown() {

            setRemaining(
                Math.max(
                    0,
                    Math.ceil(
                        (retryUntil - Date.now()) / 1000
                    )
                )
            );

        }

        updateCountdown();

        if (!retryUntil || retryUntil <= Date.now()) {
            return;
        }

        const interval = setInterval(
            updateCountdown,
            1000
        );

        return () => clearInterval(interval);

    }, [retryUntil]);

    return remaining;

}