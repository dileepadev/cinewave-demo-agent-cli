import json
import requests
from config.settings import CINEWAVE_CORE_API_URI, REQUEST_TIMEOUT


def get_bookings_for_user(user_id: str) -> str:
    """
    Fetches all bookings for a specific user from the API endpoint.

    Makes a GET request to /v1/bookings/user/{user_id} and returns a list of bookings.
    Each booking includes the booking ID, showtime ID, user ID, booked seats,
    status, and booking time.

    Example usage:
        get_bookings_for_user("684b2a8b66f891e5c04ecf71")

    Example response:
    [
        {
            "_id": "684b2a8b66f891e5c04ecf71",
            "showtime_id": "684ad48d2df1deb1a7926053",
            "user_id": "60f5a9f2a9a4b45678900001",
            "seats": ["A01", "A02", "A03"],
            "status": "booked",
            "booking_time": "2025-07-17T17:49:41.369Z"
        }
    ]

    :param user_id: The ID of the user whose bookings are to be fetched.
    :return: Bookings information as a JSON string or an error message.
    """
    cinewave_core_api_uri: str = f"{CINEWAVE_CORE_API_URI}/bookings/user/{user_id}"
    try:
        response = requests.get(cinewave_core_api_uri, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        return json.dumps({"error": str(e)})


def create_booking(
    showtime_id: str,
    user_id: str,
    seats: list[str],
    status: str = "booked",
) -> str:
    """
    Creates a new booking via the API.

    Makes a POST request to /v1/bookings to create a booking with the given details.
    The request body includes the showtime ID, user ID, seat list, booking status,
    and booking timestamp.

    Example usage:
        create_booking("684ad48d2df1deb1a7926056", "60f5a9f2a9a4b45678900001", ["A01", "A02"], "booked")

    Request payload:
    {
        "showtime_id": "684ad48d2df1deb1a7926056",
        "user_id": "60f5a9f2a9a4b45678900001",
        "seats": ["A01", "A02"],
        "status": "booked"
    }

    Example response:
    {
        "_id": "687bdb8625193ce4f03b7db1",
        "showtime_id": "684ad48d2df1deb1a7926056",
        "user_id": "60f5a9f2a9a4b45678900001",
        "seats": ["A01", "A02"],
        "status": "booked",
        "booking_time": "2025-07-17T17:49:25.489Z"
    }

    :param showtime_id: The ID of the showtime.
    :param user_id: The ID of the user making the booking.
    :param seats: A list of seat identifiers (e.g., ["A01", "A02"]).
    :param status: The status of the booking (default is "booked").
    :param booking_time: The booking time in ISO format (default is current UTC time).
    :return: Booking information as a JSON string or an error message.
    """
    import datetime

    cinewave_core_api_uri: str = f"{CINEWAVE_CORE_API_URI}/bookings"
    booking_time = datetime.datetime.now(
        datetime.timezone.utc).isoformat().replace("+00:00", "Z")

    payload = {
        "showtime_id": showtime_id,
        "user_id": user_id,
        "seats": seats,
        "status": status,
        "booking_time": booking_time
    }
    headers = {"Content-Type": "application/json"}

    try:
        response = requests.post(
            cinewave_core_api_uri,
            data=json.dumps(payload),
            headers=headers,
            timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        return json.dumps({"error": str(e)})


def delete_booking(booking_id: str) -> str:
    """
    Deletes a booking from the API.

    Makes a DELETE request to /v1/bookings/{booking_id} to remove a booking.

    Example usage:
        delete_booking("687bdb8625193ce4f03b7db1")

    Example response:
        "Booking deleted successfully"  # Example string response

    :param booking_id: The ID of the booking to delete.
    :return: Result of the delete operation as a string or an error message.
    """
    cinewave_core_api_uri: str = f"{CINEWAVE_CORE_API_URI}/bookings/{booking_id}"
    try:
        response = requests.delete(
            cinewave_core_api_uri, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.text if response.text else json.dumps({"success": True})
    except requests.RequestException as e:
        return json.dumps({"error": str(e)})
