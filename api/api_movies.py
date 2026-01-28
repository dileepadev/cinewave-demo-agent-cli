import json
import requests
from config.settings import CINEWAVE_CORE_API_URI, REQUEST_TIMEOUT


def get_movies() -> str:
    """
    Fetches all movies from the API endpoint.

    Makes a GET request to /v1/movies and returns a list of movies.
    Each movie includes details such as ID, title, description, release date, poster URL,
    duration, genre(s), language, and rating.

    Example response:
    [
        {
            "_id": "684ad2952df1deb1a7926047",
            "title": "Superman",
            "description": "Clark Kent embraces his Kryptonian heritage while protecting Earth.",
            "release_date": "2025-07-11",
            "poster": "https://cinewavest001.blob.core.windows.net/public/movies/684ad2952df1deb1a7926047.webp",
            "duration": 129,
            "genre": ["Action", "Sci-Fi"],
            "language": "English",
            "rating": "PG-13"
        }
    ]

    :return: Movies information as a JSON string or an error message.
    """
    cinewave_core_api_uri: str = f"{CINEWAVE_CORE_API_URI}/movies"
    try:
        response = requests.get(cinewave_core_api_uri, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        return json.dumps({"error": str(e)})


def get_movies_by_id(movie_id: str) -> str:
    """
    Fetches details of a specific movie by its ID from the API endpoint.

    Makes a GET request to /v1/movies/{movie_id} and returns the movie details.
    The response includes fields such as ID, title, description, release date, poster URL,
    duration, genre(s), language, and rating.

    Example usage:
        get_movies_by_id("684ad2952df1deb1a7926047")

    Example response:
        {
            "_id": "684ad2952df1deb1a7926047",
            "title": "Superman",
            "description": "Clark Kent embraces his Kryptonian heritage while protecting Earth.",
            "release_date": "2025-07-11",
            "poster": "https://cinewavest001.blob.core.windows.net/public/movies/684ad2952df1deb1a7926047.webp",
            "duration": 129,
            "genre": ["Action", "Sci-Fi"],
            "language": "English",
            "rating": "PG-13"
        }

    :param movie_id: The ID of the movie to retrieve.
    :return: Movie information as a JSON string or an error message.
    """
    cinewave_core_api_uri: str = f"{CINEWAVE_CORE_API_URI}/movies/{movie_id}"
    try:
        response = requests.get(cinewave_core_api_uri, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        return json.dumps({"error": str(e)})
