import json
import requests
from config.settings import CINEWAVE_CORE_API_URI, REQUEST_TIMEOUT


def get_showtimes() -> str:
    """
    Fetches all showtimes from the API endpoint.

    Makes a GET request to the /v1/showtimes endpoint and returns a list of showtimes.
    Each showtime includes the showtime ID, movie ID, hall ID, and start time.

    Example response:
    [
        {
            "_id": "684ad48d2df1deb1a7926053",
            "movie_id": "684ad2952df1deb1a7926046",
            "hall_id": "684ad3092df1deb1a792604b",
            "start_time": "2025-07-17T16:08:06.003Z"
        }
    ]

    :return: Showtimes information as a JSON string or an error message.
    """
    cinewave_core_api_uri: str = f"{CINEWAVE_CORE_API_URI}/showtimes"
    try:
        response = requests.get(cinewave_core_api_uri, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        return json.dumps({"error": str(e)})


def get_available_seats(showtime_id: str) -> str:
    """
    Fetches the available seats for a specific showtime from the API endpoint.

    Makes a GET request to /v1/showtimes/{showtime_id}/available-seats to retrieve 
    seat availability information for the given showtime.

    Example usage:
        get_available_seats("684ad48d2df1deb1a7926053")

    Example response:
    {
        "showtime_id": "684ad48d2df1deb1a7926053",
        "available_seats": ["A01","A02","A03","A04","A05","A06"]
    }

    :param showtime_id: The ID of the showtime for which to fetch available seats.
    :return: A JSON string with the showtime ID and a list of available seat identifiers,
             or an error message in JSON format.
    """
    cinewave_core_api_uri: str = f"{CINEWAVE_CORE_API_URI}/showtimes/{showtime_id}/available-seats"
    try:
        response = requests.get(cinewave_core_api_uri, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        return json.dumps({"error": str(e)})


def get_booked_seats(showtime_id: str) -> str:
    """
    Fetches the booked seats for a specific showtime from the API endpoint.

    Makes a GET request to /v1/showtimes/{showtime_id}/booked-seats to retrieve 
    information about seats that have already been booked.

    Example usage:
        get_booked_seats("684ad48d2df1deb1a7926053")

    Example response:
    {
        "showtime_id": "684ad48d2df1deb1a7926053",
        "booked_seats": ["B03","B04"]
    }

    :param showtime_id: The ID of the showtime for which to fetch booked seats.
    :return: A JSON string containing the showtime ID and a list of booked seat identifiers,
             or an error message in JSON format.
    """
    cinewave_core_api_uri: str = f"{CINEWAVE_CORE_API_URI}/showtimes/{showtime_id}/booked-seats"
    try:
        response = requests.get(cinewave_core_api_uri, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        return json.dumps({"error": str(e)})
