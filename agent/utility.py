
def calculate_utility(movie, preferences):

    # Genre score
    preferred_genres = preferences["preferred_genres"]

    matching_genres = (
        set(movie["genres"]) & set(preferred_genres)
    )

    if preferred_genres:
        genre_score = (
            len(matching_genres) / len(preferred_genres)
        ) * 100
    else:
        genre_score = 100

    # Rating score
    rating_score = (movie["rating"] / 10) * 100

    # Duration score
    preferred_duration = preferences["preferred_duration"]

    difference = abs(
        movie["duration"] - preferred_duration
    )

    duration_score = max(
        0,
        100 - (
            difference / preferences["maximum_duration"]
        ) * 100
    )

    # Read weights
    weights = preferences["weights"]

    utility = (
        weights["genre"] * genre_score +
        weights["rating"] * rating_score +
        weights["duration"] * duration_score
    )

    return round(utility, 2)
