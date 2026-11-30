from src.database_manager import DatabaseManager
from src.seed import DatabaseSeeder

if __name__ == "__main__":
    # print("Updating schema ...")
    # DatabaseManager.initialize(pool_size=3)
    # DatabaseManager.update_database_scheme("sql/02_update_author_relationships.sql")
    # print("schema successfully updated.")

    DatabaseManager.reset_database()
    print("Inserting data ...")
    seeder = DatabaseSeeder()

    seeder.seed_labs()
    seeder.seed_currencies()
    seeder.seed_publishers()
    seeder.seed_keywords()
    seeder.seed_authors()
    seeder.seed_regular_books()
    seeder.seed_periodics()
    seeder.seed_scientific_reports()
    seeder.seed_thesis()
    seeder.seed_users()
