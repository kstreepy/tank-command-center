# cli.py

import argparse
from typing import Any, Dict, List

from tcc.sleeper_client import SleeperClient
from tcc.league_loader import load_league_data
from tcc.tank_metrics import compute_standings, compute_tank_scores
from tcc.draft_order import compute_projected_draft_order
from tcc.utils import write_json, write_csv_from_mapping


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Tank Command Center – MVP v0.1"
    )
    parser.add_argument(
        "--league",
        type=str,
        required=True,
        help="Sleeper league ID (e.g., 1206642136385060864)",
    )
    parser.add_argument(
        "--year",
        type=str,
        default="2025",
        help="Season year (default: 2025; not strictly required for Sleeper)",
    )
    parser.add_argument(
        "--start-week",
        type=int,
        default=1,
        help="First week to include (default: 1)",
    )
    parser.add_argument(
        "--end-week",
        type=int,
        default=14,
        help="Last week to include (default: 14)",
    )
    return parser.parse_args()


def standings_to_dicts(
    standings: Dict[int, Any],
    tank_scores: Dict[int, int],
) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for rid, s in standings.items():
        rows.append(
            {
                "roster_id": rid,
                "team_name": s.team_name,
                "wins": s.wins,
                "losses": s.losses,
                "ties": s.ties,
                "points_for": round(s.points_for, 2),
                "points_against": round(s.points_against, 2),
                "tank_score": tank_scores.get(rid, 0),
            }
        )
    return rows


def draft_order_to_dicts(
    draft_order: List[Any],
) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for pick, entry in enumerate(draft_order, start=1):
        rows.append(
            {
                "pick": pick,
                "roster_id": entry.roster_id,
                "team_name": entry.team_name,
                "wins": entry.wins,
                "losses": entry.losses,
                "ties": entry.ties,
                "points_for": round(entry.points_for, 2),
                "points_against": round(entry.points_against, 2),
            }
        )
    return rows


def main() -> None:
    args = parse_args()

    client = SleeperClient()
    league = load_league_data(
        league_id=args.league,
        season=args.year,
        start_week=args.start_week,
        end_week=args.end_week,
        client=client,
    )

    print(f"TANK COMMAND CENTER – MVP v0.1")
    print(f"League: {league.name} ({league.league_id}), Season {league.season}")
    print(f"Weeks: {args.start_week}–{args.end_week}")
    print()

    standings = compute_standings(league)
    tank_scores = compute_tank_scores(standings)
    draft_order = compute_projected_draft_order(standings)

    # Prepare rows
    standings_rows = standings_to_dicts(standings, tank_scores)
    draft_rows = draft_order_to_dicts(draft_order)

    # Write outputs
    standings_json = write_json("standings.json", standings_rows)
    draft_json = write_json("draft_order.json", draft_rows)

    standings_csv = write_csv_from_mapping("standings.csv", standings_rows)
    draft_csv = write_csv_from_mapping("draft_order.csv", draft_rows)

    print("Outputs written:")
    print(f"  Standings JSON: {standings_json}")
    print(f"  Draft order JSON: {draft_json}")
    print(f"  Standings CSV:   {standings_csv}")
    print(f"  Draft order CSV: {draft_csv}")


if __name__ == "__main__":
    main()
