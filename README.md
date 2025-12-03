# Tank Command Center (MVP)

Tank Command Center is a Sleeper companion tool that:
- Fetches league data via the Sleeper public API
- Computes basic standings (record, points for, points against)
- Produces a simple **projected draft order**
- Computes a basic **Tank Score** (record rank - PF rank)

This is the **MVP v0.1** skeleton focused on:
- Clean, modular Python code
- Command-line usage
- JSON/CSV outputs for further analysis

Future plans:
- Max Potential Points (lineup-aware)
- More flexible draft-order rules
- Web API + frontend dashboard
- Draft assist tools (probabilities, simulations)
- Dynasty analytics (age curves, tendencies)

## Setup

```bash
python -m venv .venv
.\.venv\Scripts\activate   # PowerShell on Windows

pip install -r requirements.txt