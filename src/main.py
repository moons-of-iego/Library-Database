from src.database_manager import DatabaseManager
from src.seed import seed_database, make_api_requests
import src.config as config
from pathlib import Path


def database_initialisation(
    force_reload_data: bool = False,
    force_reload_API: bool = False,
):
    """Initializes the connection pool, fetches API data if needed, and seeds the database."""
    DatabaseManager.initialize(pool_size=3)

    make_api_requests(force_reload=force_reload_API)
    seed_database(force_reload=force_reload_data)


if __name__ == "__main__":
    database_initialisation(force_reload_data=True)
    DatabaseManager.update_database_scheme(Path("sql/01b_views.sql"))
