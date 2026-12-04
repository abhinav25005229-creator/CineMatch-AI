
import { useEffect, useState } from "react";
import "./App.css";

const API = "http://127.0.0.1:8000";
const IMAGE = "https://image.tmdb.org/t/p/";

function poster(path, size = "w500") {
  return path ? `${IMAGE}${size}${path}` : "";
}

async function apiRequest(url) {
  const response = await fetch(url);

  if (!response.ok) {
    throw new Error(`API error: ${response.status}`);
  }

  return response.json();
}

function MovieCard({ movie, onClick }) {
  const breakdown = movie.score_breakdown;

  return (
    <article
      className="movie-card"
      onClick={() => onClick(movie.id)}
    >
      <div className="poster-wrap">
        {movie.poster_path ? (
          <img
            src={poster(movie.poster_path)}
            alt={movie.title}
            loading="lazy"
          />
        ) : (
          <div className="poster-placeholder">No poster</div>
        )}

        <div className="poster-overlay">
          <span className="play-icon">▶</span>
          <span>View details</span>
        </div>
      </div>

      <div className="movie-info">
        <h3>{movie.title}</h3>

        <div className="movie-meta">
          <span className="rating">
            ★ {(movie.vote_average || 0).toFixed(1)}
          </span>
          <span>{movie.release_date?.slice(0, 4) || "N/A"}</span>
        </div>

        {movie.recommendation_score !== undefined && (
          <div className="match-score">
            <span>AI Match</span>
            <strong>{movie.recommendation_score}%</strong>
          </div>
        )}

        {breakdown && (
          <div className="score-breakdown">
            <small>Score breakdown</small>

            {Object.entries(breakdown).map(([key, value]) => (
              <div key={key} className="score-item">
                <span>
                  {key.replace("_", " ").replace(/\b\w/g, (c) =>
                    c.toUpperCase()
                  )}
                </span>
                <strong>{value}</strong>
              </div>
            ))}
          </div>
        )}

        {movie.recommendation_reasons?.length > 0 && (
          <div className="recommendation-reasons">
            {movie.recommendation_reasons.map((reason, index) => (
              <small key={index}>✓ {reason}</small>
            ))}
          </div>
        )}
      </div>
    </article>
  );
}

function MovieRow({ title, movies, onMovieClick }) {
  if (!movies?.length) return null;

  return (
    <section className="movie-section">
      <div className="section-heading">
        <h2>{title}</h2>
        <span>{movies.length} movies</span>
      </div>

      <div className="movie-row">
        {movies.map((movie) => (
          <MovieCard
            key={movie.id}
            movie={movie}
            onClick={onMovieClick}
          />
        ))}
      </div>
    </section>
  );
}

export default function App() {
  const [popular, setPopular] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [genres, setGenres] = useState([]);

  const [selectedGenres, setSelectedGenres] = useState([]);
  const [genreRatings, setGenreRatings] = useState({});

  const [minRating, setMinRating] = useState(0);
  const [maxRuntime, setMaxRuntime] = useState("");

  const [search, setSearch] = useState("");
  const [searchResults, setSearchResults] = useState(null);

  const [loading, setLoading] = useState(true);
  const [recommendationsLoading, setRecommendationsLoading] =
    useState(false);

  const [error, setError] = useState("");

  const [selectedMovie, setSelectedMovie] = useState(null);
  const [detailsLoading, setDetailsLoading] = useState(false);

  // Load popular movies and genres
  useEffect(() => {
    async function loadInitialData() {
      try {
        setError("");

        const [popularData, genreData] = await Promise.all([
          apiRequest(`${API}/api/movies/popular`),
          apiRequest(`${API}/api/genres`)
        ]);

        setPopular(popularData.movies || []);
        setGenres(genreData.genres || []);

      } catch (err) {
        console.error(err);

        setError(
          "Could not connect to CineMatch AI backend. Make sure FastAPI is running."
        );
      } finally {
        setLoading(false);
      }
    }

    loadInitialData();
  }, []);

  // Load personalized recommendations
  useEffect(() => {
    let cancelled = false;

    async function loadRecommendations() {
      try {
        setRecommendationsLoading(true);

        const params = new URLSearchParams();

        params.set("limit", "20");
        params.set("min_rating", String(minRating));

        // Send selected genres
        selectedGenres.forEach((id) => {
          params.append("preferred_genres", String(id));
        });

        // Send individual genre ratings
        selectedGenres.forEach((id) => {
          params.append(
            "genre_ratings",
            `${id}:${genreRatings[id] || 3}`
          );
        });

        // Send runtime constraint
        if (maxRuntime) {
          params.set("max_runtime", maxRuntime);
        }

        const data = await apiRequest(
          `${API}/api/recommendations?${params.toString()}`
        );

        if (!cancelled) {
          setRecommendations(data.recommendations || []);
        }

      } catch (err) {
        console.error("Recommendation error:", err);

        if (!cancelled) {
          setError("Could not load recommendations. Please try again.");
        }

      } finally {
        if (!cancelled) {
          setRecommendationsLoading(false);
        }
      }
    }

    loadRecommendations();

    return () => {
      cancelled = true;
    };

  }, [selectedGenres, genreRatings, minRating, maxRuntime]);

  // Select or deselect a genre
  function toggleGenre(id) {
    setSelectedGenres((current) =>
      current.includes(id)
        ? current.filter((genreId) => genreId !== id)
        : [...current, id]
    );

    setGenreRatings((current) => {
      if (current[id] !== undefined) {
        const updated = { ...current };
        delete updated[id];
        return updated;
      }

      return {
        ...current,
        [id]: 3
      };
    });
  }

  // Update individual genre rating
  function updateGenreRating(id, rating) {
    setGenreRatings((current) => ({
      ...current,
      [id]: Number(rating)
    }));
  }

  // Reset all filters
  function resetFilters() {
    setSelectedGenres([]);
    setGenreRatings({});
    setMinRating(0);
    setMaxRuntime("");
  }

  // Search movies
  async function handleSearch(event) {
    event.preventDefault();

    const query = search.trim();

    if (!query) {
      setSearchResults(null);
      return;
    }

    try {
      setError("");

      const data = await apiRequest(
        `${API}/api/movies/search?query=${encodeURIComponent(query)}`
      );

      setSearchResults(data.movies || []);

    } catch (err) {
      console.error(err);
      setError("Movie search failed. Please try again.");
    }
  }

  // Open movie details
  async function openMovie(movieId) {
    setSelectedMovie(null);
    setDetailsLoading(true);

    try {
      const [details, credits] = await Promise.all([
        apiRequest(`${API}/api/movies/${movieId}`),
        apiRequest(`${API}/api/movies/${movieId}/credits`)
      ]);

      setSelectedMovie({
        ...details,
        credits
      });

    } catch (err) {
      console.error(err);
      setError("Could not load movie details.");

    } finally {
      setDetailsLoading(false);
    }
  }

  const hero = popular[0];

  return (
    <div className="app">
      {/* NAVBAR */}
      <header className="navbar">
        <a className="brand" href="#">
          <span className="brand-mark">C</span>
          <span>
            CINE<span className="brand-light">MATCH</span>
          </span>
          <small>AI</small>
        </a>

        <nav className="nav-links">
          <a href="#home">Home</a>
          <a href="#trending">Trending</a>
          <a href="#recommendations">For You</a>
        </nav>

        <form className="search-box" onSubmit={handleSearch}>
          <span>⌕</span>

          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search movies..."
          />

          <button type="submit">Search</button>
        </form>
      </header>

      <main>
        {error && (
          <div className="error-banner">{error}</div>
        )}

        {/* HERO SECTION */}
        <section className="hero" id="home">
          {hero?.backdrop_path && (
            <img
              className="hero-image"
              src={poster(hero.backdrop_path, "w1280")}
              alt=""
            />
          )}

          <div className="hero-shade" />

          <div className="hero-content">
            <div className="eyebrow">
              <span className="live-dot" />
              YOUR PERSONAL MOVIE DISCOVERY ENGINE
            </div>

            <h1>
              Discover your
              <br />
              <span>next obsession.</span>
            </h1>

            <p>
              Not sure what to watch? Let CineMatch AI find movies
              that match your taste, mood and preferences.
            </p>

            <div className="hero-actions">
              <a href="#recommendations" className="primary-btn">
                Explore recommendations <span>→</span>
              </a>

              {hero && (
                <button
                  className="secondary-btn"
                  onClick={() => openMovie(hero.id)}
                >
                  View featured movie
                </button>
              )}
            </div>

            {hero && (
              <div className="featured-meta">
                <span>★ {hero.vote_average?.toFixed(1)} TMDB</span>
                <span>{hero.release_date?.slice(0, 4)}</span>
                <span>Trending now</span>
              </div>
            )}
          </div>

          {hero && (
            <div className="hero-featured">
              <span>FEATURED MOVIE</span>
              <strong>{hero.title}</strong>
            </div>
          )}
        </section>

        {/* FILTER SECTION */}
        <section className="filter-section">
          <div className="filter-top">
            <div>
              <span className="eyebrow">MAKE IT PERSONAL</span>
              <h2>Find your kind of movie</h2>
            </div>

            <button
              className="reset-btn"
              onClick={resetFilters}
            >
              Reset filters ↺
            </button>
          </div>

          {/* GENRE SELECTION */}
          <div className="filter-label">
            CHOOSE YOUR GENRES
          </div>

          <div className="genre-list">
            {genres.map((genre) => (
              <button
                key={genre.id}
                className={`genre-chip ${
                  selectedGenres.includes(genre.id) ? "active" : ""
                }`}
                onClick={() => toggleGenre(genre.id)}
              >
                {genre.name}

                {selectedGenres.includes(genre.id) && (
                  <span> ✓</span>
                )}
              </button>
            ))}
          </div>

          {/* GENRE RATINGS */}
          {selectedGenres.length > 0 && (
            <div className="genre-rating-section">
              <div className="filter-label">
                RATE YOUR GENRE PREFERENCES (1–5)
              </div>

              <p>
                Give higher ratings to genres you enjoy more.
                CineMatch uses these ratings to rank your movies.
              </p>

              <div className="genre-rating-list">
                {selectedGenres.map((id) => {
                  const genre = genres.find(
                    (item) => item.id === id
                  );

                  return (
                    <label
                      key={id}
                      className="genre-rating-item"
                    >
                      <span>{genre?.name}</span>

                      <select
                        value={genreRatings[id] || 3}
                        onChange={(e) =>
                          updateGenreRating(id, e.target.value)
                        }
                      >
                        <option value="1">★ 1 - Low</option>
                        <option value="2">★★ 2</option>
                        <option value="3">★★★ 3 - Average</option>
                        <option value="4">★★★★ 4</option>
                        <option value="5">★★★★★ 5 - High</option>
                      </select>
                    </label>
                  );
                })}
              </div>
            </div>
          )}

          {/* OTHER FILTERS */}
          <div className="filter-controls">
            <label>
              <span>Minimum TMDB rating</span>

              <select
                value={minRating}
                onChange={(e) =>
                  setMinRating(Number(e.target.value))
                }
              >
                <option value="0">Any rating</option>
                <option value="5">5.0+</option>
                <option value="6">6.0+</option>
                <option value="7">7.0+</option>
                <option value="8">8.0+</option>
              </select>
            </label>

            <label>
              <span>Maximum runtime</span>

              <select
                value={maxRuntime}
                onChange={(e) =>
                  setMaxRuntime(e.target.value)
                }
              >
                <option value="">Any duration</option>
                <option value="90">90 minutes</option>
                <option value="120">120 minutes</option>
                <option value="150">150 minutes</option>
                <option value="180">180 minutes</option>
              </select>
            </label>
          </div>
        </section>

        {/* SEARCH RESULTS */}
        {searchResults !== null && (
          <MovieRow
            title={`Search results for "${search}"`}
            movies={searchResults}
            onMovieClick={openMovie}
          />
        )}

        {/* RECOMMENDATIONS */}
        <div id="recommendations">
          <div className="ai-heading">
            <div>
              <span className="eyebrow">
                POWERED BY YOUR PREFERENCES
              </span>

              <h2>
                <span className="ai-spark">✦</span> Made for you
              </h2>

              <p>
                Recommendations ranked by CineMatch's utility scoring engine.
              </p>
            </div>

            <span className="ai-tag">
              AI RECOMMENDATIONS
            </span>
          </div>

          {recommendationsLoading && (
            <div className="loading-state">
              Updating your recommendations...
            </div>
          )}

          <MovieRow
            title="Your recommendations"
            movies={recommendations}
            onMovieClick={openMovie}
          />

          {!recommendations.length &&
            !recommendationsLoading &&
            !loading && (
              <p className="empty-state">
                No matching movies found. Try changing your filters.
              </p>
            )}
        </div>

        {/* POPULAR MOVIES */}
        <div id="trending">
          <MovieRow
            title="Popular right now"
            movies={popular}
            onMovieClick={openMovie}
          />
        </div>

        {loading && (
          <div className="loading-state">
            Loading your movies...
          </div>
        )}
      </main>

      {/* FOOTER */}
      <footer className="footer">
        <div className="brand">
          <span className="brand-mark">C</span>
          CINE<span className="brand-light">MATCH</span>
          <small>AI</small>
        </div>

        <p>Discover better. Watch smarter.</p>

        <p className="tmdb-credit">
          This product uses the TMDB API but is not endorsed or certified by TMDB.
        </p>
      </footer>

      {/* MOVIE DETAILS MODAL */}
      {(selectedMovie || detailsLoading) && (
        <div
          className="modal-backdrop"
          onClick={() => {
            setSelectedMovie(null);
            setDetailsLoading(false);
          }}
        >
          <div
            className="movie-modal"
            onClick={(e) => e.stopPropagation()}
          >
            <button
              className="modal-close"
              onClick={() => setSelectedMovie(null)}
            >
              ×
            </button>

            {detailsLoading && (
              <div className="loading-state">
                Loading movie details...
              </div>
            )}

            {selectedMovie && (
              <>
                {selectedMovie.backdrop_path && (
                  <img
                    className="modal-backdrop-image"
                    src={poster(
                      selectedMovie.backdrop_path,
                      "w1280"
                    )}
                    alt=""
                  />
                )}

                <div className="modal-content">
                  <span className="eyebrow">
                    MOVIE DETAILS
                  </span>

                  <h2>{selectedMovie.title}</h2>

                  <div className="modal-meta">
                    <span>
                      ★ {selectedMovie.vote_average?.toFixed(1)} TMDB
                    </span>

                    <span>{selectedMovie.release_date}</span>

                    <span>
                      {selectedMovie.runtime || "N/A"} min
                    </span>
                  </div>

                  <p>{selectedMovie.overview}</p>

                  <div className="detail-genres">
                    {selectedMovie.genres?.map((genre) => (
                      <span key={genre.id}>
                        {genre.name}
                      </span>
                    ))}
                  </div>

                  <h3>Director</h3>

                  <p>
                    {selectedMovie.credits?.directors
                      ?.map((person) => person.name)
                      .join(", ") || "Not available"}
                  </p>

                  <h3>Cast</h3>

                  <div className="cast-list">
                    {selectedMovie.credits?.cast
                      ?.slice(0, 8)
                      .map((person) => (
                        <div
                          className="cast-person"
                          key={person.id}
                        >
                          {person.profile_path ? (
                            <img
                              src={poster(
                                person.profile_path,
                                "w185"
                              )}
                              alt={person.name}
                            />
                          ) : (
                            <div className="cast-placeholder">
                              ?
                            </div>
                          )}

                          <strong>{person.name}</strong>
                          <span>{person.character}</span>
                        </div>
                      ))}
                  </div>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
