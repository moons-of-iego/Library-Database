from src.database_manager import DatabaseManager
from src.seed import seed_database, make_api_requests
import src.config as config


def database_initialisation(
    force_reload_database: bool = False, force_reload_API: bool = False
):
    """Creates the database, fetch the data and insert it."""
    print("Updating schema ...")
    DatabaseManager.initialize(pool_size=3)
    DatabaseManager.update_database_scheme("sql/01_schema_db.sql")
    print("schema successfully updated.")

    make_api_requests(force_reload=force_reload_API)
    seed_database(force_reload=force_reload_database)


if __name__ == "__main__":
    database_initialisation(force_reload_API=False, force_reload_database=True)
