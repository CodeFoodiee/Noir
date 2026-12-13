
import { motion, useReducedMotion } from "motion/react";

import {
    BrainCircuit,
    Lightbulb,
    Clapperboard,
    Database,
    Binary,
    Network,
    Sparkles,
    ArrowDown,
    Code2,
} from "lucide-react";

import "../styles/about.css";


const features = [
    {
        icon: BrainCircuit,
        title: "Intelligent",
        description:
            "Content-based machine learning that understands the characteristics of your favourite movies.",
    },
    {
        icon: Lightbulb,
        title: "Explainable",
        description:
            "Transparent recommendations that reveal why each movie was suggested.",
    },
    {
        icon: Clapperboard,
        title: "Cinematic",
        description:
            "An immersive discovery experience designed around the art of cinema.",
    },
];


const workflow = [
    {
        icon: Database,
        title: "Movie Metadata",
        description:
            "Extract meaningful features from genres, cast, directors and keywords.",
    },
    {
        icon: Binary,
        title: "TF-IDF Vectorization",
        description:
            "Transform textual movie features into numerical representations.",
    },
    {
        icon: Network,
        title: "Cosine Similarity",
        description:
            "Measure similarity between movies and rank the most relevant recommendations.",
    },
    {
        icon: Sparkles,
        title: "Explainable Recommendations",
        description:
            "Reveal shared movie characteristics to help users understand their recommendations.",
    },
];


const technologies = [
    { name: "Python", category: "Core Language" },
    { name: "React", category: "Frontend" },
    { name: "FastAPI", category: "Backend" },
    { name: "Scikit-learn", category: "Machine Learning" },
    { name: "Motion", category: "Animations" },
    { name: "TMDB", category: "Movie Metadata" },
    { name: "Vite", category: "Build Tool" },
    { name: "Pandas", category: "Data Processing" },
    { name: "NumPy", category: "Numerical Computing" },
];


export default function About() {

const shouldReduceMotion = useReducedMotion();

    return (
        <motion.section
            className="noir-about"
            initial={shouldReduceMotion? false : { opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{
                duration:shouldReduceMotion? 0 : 0.6,
                ease: [0.22, 1, 0.36, 1],
            }}
        >

            {/* Introduction */}

            <section className="about-introduction">

                <div className="about-eyebrow">
                    THE ART OF DISCOVERY
                </div>

                <h1>
                    Beyond recommendations.
                    <span>
                        Discover cinema differently.
                    </span>
                </h1>

                <p>
                    Noir is an intelligent movie discovery platform
                    combining machine learning, explainability and
                    cinematic design to help you discover your next
                    favourite film.
                </p>

            </section>


            {/* Core features */}

            <section className="about-features">

                {features.map(({ icon: Icon, title, description }) => (

                    <article
                        className="about-feature-card"
                        key={title}
                    >

                        <Icon size={36} strokeWidth={1.5} />

                        <h2>{title}</h2>

                        <p>{description}</p>

                    </article>

                ))}

            </section>


            {/* Machine learning workflow */}

            <section className="about-section">

                <div className="about-section-label">
                    THE INTELLIGENCE
                </div>

                <h2>Behind the recommendations.</h2>

                <p className="about-section-description">
                    Noir uses content-based filtering to identify
                    meaningful similarities between movies.
                </p>

                <div className="about-workflow">

                    {workflow.map(
                        ({ icon: Icon, title, description }, index) => (

                            <div
                                className="workflow-item"
                                key={title}
                            >

                                <div className="workflow-card">

                                    <div className="workflow-icon">
                                        <Icon size={26} />
                                    </div>

                                    <div className="workflow-text">

                                        <h3>{title}</h3>

                                        <p>{description}</p>

                                    </div>

                                    <span className="workflow-number">
                                        0{index + 1}
                                    </span>

                                </div>

                                {index < workflow.length - 1 && (
                                    <ArrowDown
                                        className="workflow-arrow"
                                        size={22}
                                    />
                                )}

                            </div>

                        )
                    )}

                </div>

            </section>


            {/* Technology stack */}

            <section className="about-section">

                <div className="about-section-label">
                    THE TECHNOLOGY
                </div>

                <h2>Built with modern technology.</h2>

                <p className="about-section-description">
                    A carefully selected stack combining intelligent
                    algorithms with a responsive cinematic interface.
                </p>

                <div className="technology-grid">

                    {technologies.map((technology) => (

                        <article
                            className="technology-card"
                            key={technology.name}
                        >

                            <h3>{technology.name}</h3>

                            <span>{technology.category}</span>

                        </article>

                    ))}

                </div>

            </section>

                {/* TMDB Attribution */}

<section className="tmdb-attribution">

    <div className="about-section-label">
        DATA & ATTRIBUTION
    </div>

    <h2>Powered by TMDB.</h2>

    <a
        href="https://www.themoviedb.org"
        target="_blank"
        rel="noopener noreferrer"
        aria-label="Visit The Movie Database"
    >
        <img
            src={`${import.meta.env.BASE_URL}tmdb-logo.svg`}
            alt="The Movie Database"
            className="tmdb-logo"
        />
    </a>

    <p>
        Movie information, posters, backdrops and
        ratings are provided by The Movie Database.
    </p>

    <p className="tmdb-disclaimer">
        This product uses the TMDB API but is not
        endorsed or certified by TMDB.
    </p>

</section>
            {/* Developer */}

            <section className="about-developer">

                <Code2 size={32} strokeWidth={1.5} />

                <p>DESIGNED & DEVELOPED BY</p>

                <h2>Deepesh</h2>

                <div className="about-version">
                    NOIR · VERSION 2.0
                </div>

                <p className="developer-description">
                    An exploration of machine learning,
                    software engineering and the art of cinema.
                </p>

            </section>

        </motion.section>
    );
}
