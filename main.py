
from data.movies import movies
import httpx
from agent.preferences import get_user_preferences
from agent.recommender import recommend_movies


print("\n================================")
print("       CINEMATCH AI")
print("================================")

# Collect user preferences
preferences = get_user_preferences()

# Run intelligent agent
print("\nAnalyzing your preferences...")
print("Evaluating available movies...\n")

results = recommend_movies(movies, preferences)

# Display results
print("\n========== RECOMMENDATIONS ==========\n")

if not results:

    print("No matching movies found!")
    print("Try changing your preferences.")

else:

    for index, movie in enumerate(results, start=1):

        print(f"\nRank: {index}")
        print(f"Movie: {movie['title']}")
        print(f"Genres: {', '.join(movie['genres'])}")
        print(f"Rating: {movie['rating']}")
        print(f"Duration: {movie['duration']} minutes")

        print(f"Utility Score: {movie['utility_score']}/100")

        print("\nWhy this movie?")

        for reason in movie["reasons"]:
            print(f"  - {reason}")

        print("-" * 45)
