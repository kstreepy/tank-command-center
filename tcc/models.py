# tcc/models.py

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Team:
    """Represents a user/team in the league."""

    user_id: str
    display_name: str
    roster_id: int


@dataclass
class MatchupTeamWeek:
    """Points for a single roster in a given matchup week."""

    roster_id: int
    points: float
    matchup_id: Optional[int] = None


@dataclass
class MatchupWeek:
    """All matchups for a given week."""

    week: int
    teams: List[MatchupTeamWeek] = field(default_factory=list)


@dataclass
class StandingsEntry:
    roster_id: int
    team_name: str
    wins: int = 0
    losses: int = 0
    ties: int = 0
    points_for: float = 0.0
    points_against: float = 0.0


@dataclass
class LeagueData:
    """
    Data snapshot for a given league + season:
    - teams (user info + roster id)
    - list of MatchupWeek for the regular season
    """

    league_id: str
    name: str
    season: str
    teams: Dict[int, Team]  # roster_id -> Team
    matchup_weeks: List[MatchupWeek]
    # In future: playoff brackets, settings, roster positions, etc.

    def get_team_by_roster(self, roster_id: int) -> Optional[Team]:
        return self.teams.get(roster_id)
