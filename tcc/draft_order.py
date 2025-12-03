# tcc/draft_order.py

from typing import Dict, List
from .models import StandingsEntry


def compute_projected_draft_order(
    standings: Dict[int, StandingsEntry]
) -> List[StandingsEntry]:
    """
    MVP draft order:
    - Assume all teams treated equally (no playoff / non-playoff split yet)
    - Sort primarily by record (worst record picks earlier)
    - Tiebreaker: lower points_for picks earlier

    This is a placeholder for more sophisticated hybrid rules later.
    """

    def key(entry: StandingsEntry):
        # Fewer wins, fewer PF -> picks earlier
        win_val = entry.wins + 0.5 * entry.ties
        return (win_val, entry.points_for)

    sorted_entries = sorted(standings.values(), key=key)
    return sorted_entries
