
def get_user_preferences():

    print("\n===== YOUR MOVIE PREFERENCES =====")

    # Get preferred genres
    genres = input(
        "Enter genres (comma separated) [Action,Sci-Fi]: "
    )

    if not genres.strip():
        genres = ["Action", "Sci-Fi"]
    else:
        genres = [genre.strip().title() for genre in genres.split(",")]

    # Get minimum rating
    rating = input("Minimum rating (default 7.5): ")
    rating = float(rating) if rating.strip() else 7.5

    # Get maximum duration
    max_duration = input("Maximum duration in minutes (default 130): ")
    max_duration = int(max_duration) if max_duration.strip() else 130

    # Get ideal duration
    preferred_duration = input("Preferred duration (default 110): ")
    preferred_duration = (
        int(preferred_duration) if preferred_duration.strip() else 110
    )

    # Get language
    language = input("Preferred language (default English): ")
    language = language.strip().title() if language.strip() else "English"

    # Customizable utility weights
    return {
        "preferred_genres": genres,
        "minimum_rating": rating,
        "maximum_duration": max_duration,
        "preferred_duration": preferred_duration,
        "preferred_language": language,

        "weights": {
            "genre": 0.40,
            "rating": 0.35,
            "duration": 0.25
        }
    }
