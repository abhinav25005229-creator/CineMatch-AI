
from agent.utility import calculate_utility


def recommend_movies(movies, preferences):

    recommendations = []

    for movie in movies:

        # Hard constraint checking
        if movie["rating"] < preferences["minimum_rating"]:
            continue

        if movie["duration"] > preferences["maximum_duration"]:
            continue

        if movie["language"].lower() != preferences["preferred_language"].lower():
            continue

        # Calculate utility
        score = calculate_utility(movie, preferences)

        # Find matching genres
        matching_genres = (
            set(movie["genres"]) &
            set(preferences["preferred_genres"])
        )

        # Generate explanation
        reasons = []

        if matching_genres:
            reasons.append(
                f"Matches your preferred genres: {', '.join(sorted(matching_genres))}"
            )

        if movie["rating"] >= preferences["minimum_rating"]:
            reasons.append(
                f"Rating {movie['rating']} meets your minimum requirement"
            )

        if movie["duration"] <= preferences["maximum_duration"]:
            reasons.append(
                f"Duration of {movie['duration']} minutes fits your limit"
            )

        recommendations.append({
            "title": movie["title"],
            "rating": movie["rating"],
            "duration": movie["duration"],
            "genres": movie["genres"],
            "utility_score": score,
            "reasons": reasons
        })

    # Rank by utility score
    recommendations.sort(
        key=lambda movie: movie["utility_score"],
        reverse=True
    )

    return recommendations
