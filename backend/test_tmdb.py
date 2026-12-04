from app.services.tmdb import get_movies

try:
    data = get_movies()
    print("SUCCESS!")
    print("Movies:", len(data["results"]))
    print("First movie:", data["results"][0]["title"])

except Exception as e:
    print("ERROR TYPE:", type(e).__name__)
    print("ERROR:", repr(e))