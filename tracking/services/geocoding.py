import json
import logging
from urllib.parse import urlencode
from urllib.request import urlopen
from urllib.error import URLError, HTTPError

from django.conf import settings

logger = logging.getLogger(__name__)

def get_location_details(latitude, longitude):

    api_key = settings.GEOAPIFY_API_KEY

    if not api_key:
        logger.warning("Geoapify API key is not configured.")
        return None

    params = {
        "lat": str(latitude),
        "lon": str(longitude),
        "format": "json",
        "lang": "en",
        "apiKey": api_key,
    }

    url = (
        "https://api.geoapify.com/v1/geocode/reverse?"
        + urlencode(params)
    )

    try:

        with urlopen(url, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))

        results = data.get("results", [])

        if not results:
            return None
        result = results[0]

        return {
            "address": result.get("formatted", ""),
            "area": (
                result.get("neighbourhood")
                or result.get("district")
                or ""
            ),
            "locality": (
                result.get("suburb")
                or result.get("city_district")
                or ""
            ),
            "city": (
                result.get("city")
                or result.get("town")
                or result.get("village")
                or result.get("municipality")
                or ""
            ),
        }
    except (HTTPError, URLError, TimeoutError, ValueError) as error:
        logger.warning("Geoapify reverse geocoding failed: %s", error)
        return None