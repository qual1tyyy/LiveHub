import requests
from django.conf import settings


class PandaScoreClient:
    BASE_URL = "https://api.pandascore.co"

    def __init__(self):
        self.token = settings.PANDASCORE_TOKEN

    def get(self, endpoint, params=None):
        if params is None:
            params = {}

        params["token"] = self.token

        response = requests.get(
            f"{self.BASE_URL}{endpoint}",
            params=params,
            timeout=15
        )

        response.raise_for_status()
        return response.json()

    def get_upcoming_matches(self):
        return self.get("/matches/upcoming", {
            "per_page": 50,
            "filter[videogame]": "csgo",
        })

    def get_running_matches(self):
        return self.get("/matches/running", {
            "per_page": 50,
            "filter[videogame]": "csgo",
        })

    def get_past_matches(self):
        return self.get("/matches/past", {
            "per_page": 50,
            "filter[videogame]": "csgo",
        })