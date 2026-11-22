import requests
import src.config as config
from pathlib import Path
import json
from faker import Faker


# Get Regular books
class DataGetter:
    """Allow API data retrieval and dumping on a JSON file. Should be used once to get initial data."""

    def __init__(self):
        pass

    def get_api_data(self, url: str, params: dict, entry: str, json_filepath: Path):
        """Get data from an API an dump it on a JSON file.

        Args:
            url (str): the URL to request
            params (dict): the params to feed the request with
            entry (str): the API response entry to dump
            json_filepath (str): the filepath to the JSON dump file.
        """

        data = requests.get(url, params=params, timeout=15).json()[entry]

        with json_filepath.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

        print(f"Dumped data from {url} on {json_filepath}.")


class FakeDataBuilder(Faker):
    """Gives methods to generated fake data."""

    def __init__(self, use_weighting: bool = False, country_code: str = "fr_FR"):
        super().__init__(use_weighting=use_weighting, locale=country_code)

    def generate_names(self, nb_names: int = 10):
        names = []
        for _ in range(nb_names):
            names.append(self.name())


if __name__ == "__main__":
    getter = DataGetter()
    # getter.get_api_data(
    #     url="https://openlibrary.org/search.json",
    #     params={
    #         "q": "science",
    #         "limit": 100,
    #         "fields": "title,author_name,first_publish_year,isbn,publisher,subject",
    #     },
    #     entry="docs",
    #     json_filepath=getter.regular_books,
    # )
    # # -----
    # getter.get_api_data(
    #     url="https://api.openalex.org/sources",
    #     params={
    #         "filter": "type:journal",
    #         "per-page": 100,
    #         "select": "display_name,host_organization_name,first_publication_year,last_publication_year,topics",
    #         "api_key": config.OPENALEX_API_KEY,
    #     },
    #     entry="results",
    #     json_filepath=config.json_periodics,
    # )
    # getter.get_api_data(
    #     url="https://api.openalex.org/works",
    #     params={
    #         "filter": "type:report",
    #         "per-page": 100,
    #         "select": "display_name,publication_date,primary_topic",
    #     },
    #     entry="results",
    #     json_filepath=config.json_scientific_reports,
    # )
    # getter.get_api_data(
    #     url="https://api.archives-ouvertes.fr/search",
    #     params={
    #         "q": "docType_s:THESE",
    #         "wt": "json",
    #         "rows": 100,
    #         "fl": "title_s,authFirstName_s,authLastName_s,producedDateY_i,halId_s,nntId_s,keyword_s",
    #     },
    #     entry="response",
    #     json_filepath=config.json_thesis,
    # )
