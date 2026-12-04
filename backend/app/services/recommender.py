
from datetime import date


def calculate_recommendation_score(
    movie,
    preferred_genres=None,
    genre_ratings=None
):
    preferred_genres = preferred_genres or []
    genre_ratings = genre_ratings or {}

    movie_genres = movie.get("genre_ids", [])

    # Step 1: Calculate genre preference score
    if genre_ratings:
        total_weight = sum(
            max(float(rating), 0)
            for rating in genre_ratings.values()
        )

        matched_weight = sum(
            max(float(rating), 0)
            for genre_id, rating in genre_ratings.items()
            if int(genre_id) in movie_genres
        )

        genre_score = (
            matched_weight / total_weight * 100
            if total_weight > 0 else 0
        )

    elif preferred_genres:
        matching_genres = set(movie_genres) & set(preferred_genres)

        genre_score = (
            len(matching_genres) / len(preferred_genres)
        ) * 100

    else:
        genre_score = None

    # Step 2: Calculate TMDB rating score
    rating = movie.get("vote_average", 0) or 0
    rating_score = min(max(rating * 10, 0), 100)

    # Step 3: Calculate popularity
    popularity = max(movie.get("popularity", 0) or 0, 0)

    # Step 4: Calculate recency score
    release_date = movie.get("release_date", "")
    recency_score = 0

    try:
        release_year = int(release_date[:4])
        current_year = date.today().year
        age = max(current_year - release_year, 0)

        recency_score = max(100 - age * 10, 0)

    except (ValueError, TypeError):
        recency_score = 0

    return {
        "genre_score": genre_score,
        "rating_score": rating_score,
        "popularity": popularity,
        "recency_score": recency_score
    }


def recommend_movies(
    movies,
    preferred_genres=None,
    min_rating=0,
    limit=10,
    max_runtime=None,
    genre_ratings=None
):
    preferred_genres = preferred_genres or []
    genre_ratings = genre_ratings or {}

    # Step 1: Apply rating, vote count and genre filters
    filtered_movies = [
        movie for movie in movies
        if (movie.get("vote_average", 0) or 0) >= min_rating
        and movie.get("vote_count", 0) >= 10
        and (
            not preferred_genres
            or bool(
                set(movie.get("genre_ids", []))
                & set(preferred_genres)
            )
        )
    ]

    # Step 2: Apply runtime filter when requested
    if max_runtime is not None:
        from app.services.tmdb import get_movie_runtime

        runtime_filtered = []

        for movie in filtered_movies:
            try:
                runtime = get_movie_runtime(movie["id"])

                if runtime is not None and runtime <= max_runtime:
                    movie["runtime"] = runtime
                    runtime_filtered.append(movie)

            except Exception as e:
                print(
                    f"Runtime fetch failed for movie {movie['id']}: {e}"
                )

        filtered_movies = runtime_filtered

    if not filtered_movies:
        return []

    # Step 3: Calculate maximum popularity
    max_popularity = max(
        (movie.get("popularity", 0) or 0)
        for movie in filtered_movies
    )

    recommendations = []

    # Step 4: Calculate recommendation scores
    for movie in filtered_movies:

        scores = calculate_recommendation_score(
            movie,
            preferred_genres,
            genre_ratings
        )

        popularity_score = (
            scores["popularity"] / max_popularity * 100
            if max_popularity > 0 else 0
        )

        if scores["genre_score"] is not None:
            final_score = (
                scores["genre_score"] * 0.40
                + scores["rating_score"] * 0.35
                + popularity_score * 0.15
                + scores["recency_score"] * 0.10
            )
        else:
            final_score = (
                scores["rating_score"] * 0.35
                + popularity_score * 0.15
                + scores["recency_score"] * 0.10
            ) / 0.60

        # Step 5: Generate explanations
        reasons = []

        if scores["genre_score"] is not None:
            reasons.append("Matches your genre preferences")

        if scores["rating_score"] >= 75:
            reasons.append("High TMDB user rating")

        if popularity_score >= 50:
            reasons.append("Popular among TMDB users")

        if scores["recency_score"] >= 80:
            reasons.append("Relatively recent release")

        if max_runtime is not None:
            reasons.append(
                f"Runtime of {movie['runtime']} minutes fits your limit"
            )

        # Step 6: Generate score breakdown
        if scores["genre_score"] is not None:
            score_breakdown = {
                "genre_match": round(scores["genre_score"] * 0.40, 2),
                "rating": round(scores["rating_score"] * 0.35, 2),
                "popularity": round(popularity_score * 0.15, 2),
                "recency": round(scores["recency_score"] * 0.10, 2)
            }
        else:
            score_breakdown = {
                "rating": round(
                    scores["rating_score"] * (0.35 / 0.60), 2
                ),
                "popularity": round(
                    popularity_score * (0.15 / 0.60), 2
                ),
                "recency": round(
                    scores["recency_score"] * (0.10 / 0.60), 2
                )
            }

        recommendations.append({
            **movie,
            "recommendation_score": round(final_score, 2),
            "score_breakdown": score_breakdown,
            "recommendation_reasons": reasons
        })

    # Step 7: Rank recommendations
    recommendations.sort(
        key=lambda movie: movie["recommendation_score"],
        reverse=True
    )

    return recommendations[:limit]
