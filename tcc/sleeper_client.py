# tcc/sleeper_client.py

from typing import Any, Dict, List
import requests

BASE_URL = "https://api.sleeper.app/v1"


class SleeperClient:
    """
    Thin wrapper around the Sleeper public API.

    For now, this only supports the endpoints needed for the MVP:
    - league
    - users
    - rosters
    - matchups/{week}
    """

    def __init__(self, base_url: str = BASE_URL, timeout: int = 10) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _get(self, path: str) -> Any:
        url = f"{self.base_url}{path}"
        resp = requests.get(url, timeout=self.timeout)
        resp.raise_for_status()
        return resp.json()

    def get_league(self, league_id: str) -> Dict[str, Any]:
        return self._get(f"/league/{league_id}")

    def get_league_users(self, league_id: str) -> List[Dict[str, Any]]:
        return self._get(f"/league/{league_id}/users")

    def get_league_rosters(self, league_id: str) -> List[Dict[str, Any]]:
        return self._get(f"/league/{league_id}/rosters")

    def get_matchups_for_week(self, league_id: str, week: int) -> List[Dict[str, Any]]:
        return self._get(f"/league/{league_id}/matchups/{week}")

    def get_playoff_winners_bracket(self, league_id: str) -> Any:
        """Optional: playoff bracket; used later for playoff-based draft order."""
        return self._get(f"/league/{league_id}/winners_bracket")

    def get_playoff_losers_bracket(self, league_id: str) -> Any:
        """Optional: losers/toilet bracket."""
        return self._get(f"/league/{league_id}/losers_bracket")