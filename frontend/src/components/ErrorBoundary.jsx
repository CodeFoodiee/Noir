import { Component } from "react";
import { AlertTriangle, RefreshCw } from "lucide-react";


export default class ErrorBoundary extends Component {

    constructor(props) {

        super(props);

        this.state = {
            hasError: false,
        };

    }


    static getDerivedStateFromError() {

        return {
            hasError: true,
        };

    }


    componentDidCatch(error, errorInfo) {

        if (import.meta.env.DEV) {

            console.error(
                "Noir rendering error:",
                error,
                errorInfo
            );

        }

    }


    render() {

        if (this.state.hasError) {

            return (

                <main className="error-boundary">

                    <div className="error-boundary-logo">
                        NOIR.
                    </div>

                    <AlertTriangle size={48} />

                    <h1>Something went wrong.</h1>

                    <p>
                        An unexpected error interrupted your
                        cinematic experience.
                        Please reload Noir to continue.
                    </p>

                    <button
                        type="button"
                        className="error-reload-button"
                        onClick={() => window.location.reload()}
                    >

                        <RefreshCw size={17} />

                        Reload Noir

                    </button>

                </main>

            );

        }

        return this.props.children;

    }

}