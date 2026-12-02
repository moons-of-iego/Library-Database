from src.database_manager import DatabaseManager
from src.seed import DatabaseSeeder, DataGetter
import src.config as config


if __name__ == "__main__":
    print("Updating schema ...")
    DatabaseManager.initialize(pool_size=3)
    DatabaseManager.update_database_scheme("sql/01_schema_db.sql")
    print("schema successfully updated.")

    getter = DataGetter()
    getter.get_api_data(
        url="https://api.archives-ouvertes.fr/search",
        params={
            "q": "docType_s:THESE",
            "wt": "json",
            "rows": 100,
            "fl": "title_s,authFirstName_s,authLastName_s,producedDateY_i,halId_s,nntId_s,keyword_s",
        },
        entry=["response", "docs"],
        json_filepath=config.json_thesis,
    )
    getter.clean_thesis(config.json_thesis)

    getter.get_api_data(
        url="https://openlibrary.org/search.json",
        params={
            "q": "science",
            "limit": 100,
            "fields": "title,author_name,first_publish_year,isbn,publisher,subject",
        },
        entry="docs",
        json_filepath=config.json_regular_books,
    )

    getter.clean_regular_books(config.json_regular_books)

    getter.get_api_data(
        url="https://api.openalex.org/sources",
        params={
            "filter": "type:journal",
            "per-page": 100,
            "select": "display_name,host_organization_name,first_publication_year,last_publication_year,topics",
            "api_key": config.OPENALEX_API_KEY,
        },
        entry="results",
        json_filepath=config.json_periodics,
    )

    getter.clean_periodics(config.json_periodics)

    getter.get_api_data(
        url="https://api.openalex.org/works",
        params={
            "filter": "type:report,authors_count:>0",
            "per-page": 100,
            "select": "id,doi,authorships,display_name,publication_date,primary_topic",
        },
        entry="results",
        json_filepath=config.json_scientific_reports,
    )

    getter.clean_scientific_reports(config.json_scientific_reports)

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
    seeder.seed_gives_access()
    seeder.seed_is_interested_by()
    seeder.seed_copies()
    seeder.seed_issues()
    seeder.seed_propositions()