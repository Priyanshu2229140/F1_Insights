import fastf1
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

CACHE_DIR = PROJECT_ROOT / "data" / "cache"

CACHE_DIR.mkdir(parents=True, exist_ok=True)

fastf1.Cache.configure(cache_dir=str(CACHE_DIR))


def load_race_session(year, grand_prix, session_type="R"):

    session = fastf1.get_session(
        year,
        grand_prix,
        session_type
    )

    session.load()

    return session