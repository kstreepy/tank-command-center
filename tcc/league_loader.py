# tcc/league_loader.py

from typing import Dict, List
from .sleeper_client import SleeperClient
from .models import LeagueData, Team, MatchupTeamWeek, MatchupWeek


def build_teams(users: List[dict], rosters: List[dict]) -> Dict[int, Team]:
    """
    Build a mapping of roster_id -> Team using Sleeper users + rosters.
    """
    users_by_id = {u["user_id"]: u for u in users}
    teams: Dict[int, Team] = {}

    for r in rosters:
        roster_id = r["roster_id"]
        owner_id = r.get("owner_id")
        user = users_by_id.get(owner_id, {})
        metadata = user.get("metadata") or {}
        display_name = (
            metadata.get("team_name")
            or user.get("display_name")
            or user.get("username")
            or f"owner_{owner_id}"
        )
        teams[roster_id] = Team(
            user_id=owner_id,
            display_name=display_name,
            roster_id=roster_id,
        )

    return teams


def build_matchup_weeks(
    league_id: str,
    client: SleeperClient,
    start_week: int,
    end_week: int,
) -> List[MatchupWeek]:
    """
    Fetch matchups for each week and convert to MatchupWeek objects.

    - Skips weeks with no matchups.
    - Skips weeks where every team has 0 points (future / not yet played).
    """
    matchup_weeks: List[MatchupWeek] = []

    for week in range(start_week, end_week + 1):
        raw_matchups = client.get_matchups_for_week(league_id, week)
        if not raw_matchups:
            # No data at all for this week
            continue

        # If everyone has 0 points, this is likely a future/unplayed week – skip it
        if all(float(m.get("points", 0.0)) == 0.0 for m in raw_matchups):
            continue

        teams = []
        for m in raw_matchups:
            roster_id = m["roster_id"]
            points = float(m.get("points", 0.0))
            matchup_id = m.get("matchup_id")
            teams.append(
                MatchupTeamWeek(
                    roster_id=roster_id,
                    points=points,
                    matchup_id=matchup_id,
                )
            )

        matchup_weeks.append(MatchupWeek(week=week, teams=teams))

    return matchup_weeks


def load_league_data(
    league_id: str,
    season: str,
    start_week: int,
    end_week: int,
    client: SleeperClient | None = None,
) -> LeagueData:
    """
    Top-level function to construct a LeagueData object from Sleeper.
    """
    client = client or SleeperClient()

    league_info = client.get_league(league_id)
    users = client.get_league_users(league_id)
    rosters = client.get_league_rosters(league_id)
    matchup_weeks = build_matchup_weeks(league_id, client, start_week, end_week)

    teams = build_teams(users, rosters)

    return LeagueData(
        league_id=league_id,
        name=league_info.get("name", f"League {league_id}"),
        season=season or league_info.get("season", ""),
        teams=teams,
        matchup_weeks=matchup_weeks,
    )
