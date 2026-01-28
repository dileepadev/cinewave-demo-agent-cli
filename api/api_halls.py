import json
import requests
from config.settings import CINEWAVE_CORE_API_URI, REQUEST_TIMEOUT


def get_halls() -> str:
    """
    Fetches all halls from the API endpoint.

    Makes a GET request to the /halls endpoint and returns a list of halls.
    Each hall includes its ID, name, and a list of seat identifiers.

    Example response:
    [
        {
            "_id": "684ad3092df1deb1a792604c",
            "name": "Hall 2",
            "seats": ["A01","A02","A03","A04","A05","A06","A07","A08","A09","A10","B01","B02","B03","B04","B05","B06","B07","B08","B09","B10","C01","C02","C03","C04","C05","C06","C07","C08","C09","C10"]
        }
    ]

    :return: Halls information as a JSON string or an error message.
    """
    cinewave_core_api_uri: str = f"{CINEWAVE_CORE_API_URI}/halls"
    try:
        response = requests.get(cinewave_core_api_uri, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        return json.dumps({"error": str(e)})
