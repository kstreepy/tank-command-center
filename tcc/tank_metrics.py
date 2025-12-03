# tcc/tank_metrics.py

from typing import Dict, List
from .models import LeagueData, StandingsEntry
from collections import defaultdict


def compute_standings(league: LeagueData) -> Dict[int, StandingsEntry]:
    """
    Compute W-L-T, PF, PA for each roster_id from matchup data.

    Uses Sleeper's matchup_id to identify head-to-head matchups.
    For now we assume standard H2H where matchup groups are size 2.
    If a group is size 1 or has no matchup_id, we only credit PF.
    """
    standings: Dict[int, StandingsEntry] = {}

    # Initialize entries
    for roster_id, team in league.teams.items():
        standings[roster_id] = StandingsEntry(
            roster_id=roster_id,
            team_name=team.display_name,
        )

    for mw in league.matchup_weeks:
        # Group teams by matchup_id for this week
        by_matchup: Dict[int | None, list[MatchupTeamWeek]] = defaultdict(list)
        for t in mw.teams:
            by_matchup[t.matchup_id].append(t)

        for matchup_id, group in by_matchup.items():
            # If we don't have a proper 2-team H2H matchup, just add PF and move on
            if len(group) != 2:
                for t in group:
                    s = standings[t.roster_id]
                    s.points_for += t.points
                continue

            t1, t2 = group[0], group[1]
            s1 = standings[t1.roster_id]
            s2 = standings[t2.roster_id]

            # PF/PA
            s1.points_for += t1.points
            s1.points_against += t2.points

            s2.points_for += t2.points
            s2.points_against += t1.points

            # W/L/T
            if t1.points > t2.points:
                s1.wins += 1
                s2.losses += 1
            elif t2.points > t1.points:
                s2.wins += 1
                s1.losses += 1
            else:
                s1.ties += 1
                s2.ties += 1

    return standings


def compute_tank_scores(standings: Dict[int, StandingsEntry]) -> Dict[int, int]:
    """
    Very simple TankScore: RecordRank - PFRank
    - higher positive = more 'sus' (bad record but good PF)
    """
    # Rank by record (worst record first for tanking perspective)
    # We'll sort by (wins, PF) ascending, so lowest wins & PF = worst.
    roster_ids = list(standings.keys())

    def record_key(rid: int):
        s = standings[rid]
        # More losses should rank worse; fewer wins worse
        # We'll treat ties as half-win for now.
        win_val = s.wins + 0.5 * s.ties
        return (-win_val, s.points_for)  # negative for descending wins

    def pf_key(rid: int):
        return standings[rid].points_for

    sorted_by_record = sorted(roster_ids, key=record_key, reverse=True)
    sorted_by_pf = sorted(roster_ids, key=pf_key, reverse=True)

    record_rank = {rid: rank for rank, rid in enumerate(sorted_by_record, start=1)}
    pf_rank = {rid: rank for rank, rid in enumerate(sorted_by_pf, start=1)}

    tank_scores: Dict[int, int] = {}
    for rid in roster_ids:
        tank_scores[rid] = record_rank[rid] - pf_rank[rid]

    return tank_scores
