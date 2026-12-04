
import requests

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from app.services.tmdb import (
    get_movies,
    search_movies,
    get_movie_genres,
    get_movie_details,
    get_movie_credits,
    get_similar_movies
)

from app.services.recommender import recommend_movies


app = FastAPI(
    title="CineMatch AI",
    description="AI-powered Movie Recommendation API",
    version="1.0.0"
)


# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Home Route
@app.get("/")
def home():
    return {
        "message": "Welcome to CineMatch AI",
        "status": "Backend running"
    }


# 1. Popular Movies API
@app.get("/api/movies/popular")
def popular_movies(
    page: int = Query(1, ge=1)
):
    try:
        data = get_movies(page)

        return {
            "page": data["page"],
            "total_pages": data["total_pages"],
            "total_results": data["total_results"],
            "movies": data["results"]
        }

    except requests.RequestException as e:
        print("POPULAR MOVIES ERROR:", repr(e))
        raise HTTPException(
            status_code=502,
            detail="Unable to fetch popular movies from TMDB"
        )


# 2. Movie Search API
@app.get("/api/movies/search")
def movie_search(
    query: str = Query(..., min_length=1)
):
    try:
        data = search_movies(query)

        return {
            "query": query,
            "total_results": data["total_results"],
            "movies": data["results"]
        }

    except requests.RequestException as e:
        print("SEARCH ERROR:", repr(e))
        raise HTTPException(
            status_code=502,
            detail="Unable to search movies from TMDB"
        )


# 3. Movie Genres API
@app.get("/api/genres")
def movie_genres():
    try:
        data = get_movie_genres()

        return {
            "total_genres": len(data["genres"]),
            "genres": data["genres"]
        }

    except requests.RequestException as e:
        print("GENRE ERROR:", repr(e))
        raise HTTPException(
            status_code=502,
            detail="Unable to fetch movie genres from TMDB"
        )


# 4. Movie Details API
@app.get("/api/movies/{movie_id}")
def movie_details(movie_id: int):
    try:
        return get_movie_details(movie_id)

    except requests.HTTPError as e:
        if e.response is not None and e.response.status_code == 404:
            raise HTTPException(
                status_code=404,
                detail="Movie not found"
            )

        print("MOVIE DETAILS ERROR:", repr(e))
        raise HTTPException(
            status_code=502,
            detail="Unable to fetch movie details"
        )

    except requests.RequestException as e:
        print("MOVIE DETAILS ERROR:", repr(e))
        raise HTTPException(
            status_code=502,
            detail="TMDB request failed"
        )


# 5. Movie Cast and Crew API
@app.get("/api/movies/{movie_id}/credits")
def movie_credits(movie_id: int):
    try:
        data = get_movie_credits(movie_id)

        directors = [
            person for person in data["crew"]
            if person["job"] == "Director"
        ]

        return {
            "movie_id": movie_id,
            "cast": data["cast"][:20],
            "directors": directors,
            "total_cast": len(data["cast"])
        }

    except requests.HTTPError as e:
        if e.response is not None and e.response.status_code == 404:
            raise HTTPException(
                status_code=404,
                detail="Movie credits not found"
            )

        print("CREDITS ERROR:", repr(e))
        raise HTTPException(
            status_code=502,
            detail="Unable to fetch movie credits"
        )

    except requests.RequestException as e:
        print("CREDITS ERROR:", repr(e))
        raise HTTPException(
            status_code=502,
            detail="TMDB request failed"
        )


# 6. Personalized Multi-Criteria Recommendation API
@app.get("/api/recommendations")
def get_recommendations(
    page: int = Query(1, ge=1),
    min_rating: float = Query(0, ge=0, le=10),
    limit: int = Query(10, ge=1, le=20),
    preferred_genres: list[int] = Query(default=[]),
    max_runtime: int | None = Query(default=None, ge=1, le=500),
    genre_ratings: list[str] = Query(default=[])
):
    try:
        # Convert genre ratings into a dictionary
        # Example: ["28:5", "35:2"] -> {28: 5, 35: 2}

        parsed_genre_ratings = {}

        for item in genre_ratings:
            try:
                genre_id, rating = item.split(":")
                genre_id = int(genre_id)
                rating = float(rating)

                if genre_id <= 0 or not 1 <= rating <= 5:
                    raise ValueError()

                parsed_genre_ratings[genre_id] = rating

            except (ValueError, TypeError):
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Invalid genre rating. "
                        "Use format genre_id:rating, with rating from 1 to 5."
                    )
                )

        data = get_movies(page)

        recommendations = recommend_movies(
            movies=data["results"],
            preferred_genres=preferred_genres,
            min_rating=min_rating,
            limit=limit,
            max_runtime=max_runtime,
            genre_ratings=parsed_genre_ratings
        )

        return {
            "total_recommendations": len(recommendations),
            "preferences": {
                "preferred_genres": preferred_genres,
                "genre_ratings": parsed_genre_ratings,
                "minimum_rating": min_rating,
                "max_runtime": max_runtime
            },
            "recommendations": recommendations
        }

    except requests.RequestException as e:
        print("RECOMMENDATION ERROR:", repr(e))
        raise HTTPException(
            status_code=502,
            detail="Unable to fetch movies from TMDB"
        )


# 7. Similar Movies API
@app.get("/api/movies/{movie_id}/similar")
def similar_movies(movie_id: int):
    try:
        data = get_similar_movies(movie_id)

        return {
            "movie_id": movie_id,
            "total_results": data.get("total_results", 0),
            "results": data.get("results", [])
        }

    except requests.RequestException as e:
        print("SIMILAR MOVIES ERROR:", repr(e))
        raise HTTPException(
            status_code=502,
            detail="Could not fetch similar movies from TMDB"
        )
