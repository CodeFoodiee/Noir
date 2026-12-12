import { AnimatePresence, motion } from "motion/react";
import { WifiOff } from "lucide-react";


export default function NetworkStatus({ isOnline }) {

    return (

        <AnimatePresence>

            {!isOnline && (

                <motion.div
                    className="network-status"
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: [0.65, 0, 0.22, 1],
                    }}
                    role="status"
                >

                    <WifiOff size={20} />

                    <div>

                        <strong>You're offline</strong>

                        <p>
                            Check your internet connection.
                        </p>

                    </div>

                </motion.div>

            )}

        </AnimatePresence>

    );

}