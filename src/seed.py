import requests
import src.config as config
from pathlib import Path
import json
from faker import Faker
import random
from datetime import date, timedelta
from src.database_manager import DatabaseManager
from src.config import *

LABS = [
    {
        "lab_id": 1,
        "name": "LMFA - Laboratoire de Mécanique des Fluides et d'Acoustique",
    },
    {
        "lab_id": 2,
        "name": "LIRIS - Laboratoire d'InfoRmatique en Image et Systèmes d'information",
    },
    {"lab_id": 3, "name": "LTDS - Laboratoire de Tribologie et Dynamique des Systèmes"},
    {"lab_id": 4, "name": "Ampère - Génie Électrique, Électromagnétisme, Automatique"},
    {"lab_id": 5, "name": "INL - Institut des Nanotechnologies de Lyon"},
]

CURRENCIES = [
    {"currency_code": "EUR", "change_rate_to_eur": 1.0000, "date_rate": "2026-11-23"},
    {"currency_code": "USD", "change_rate_to_eur": 0.9200, "date_rate": "2026-11-23"},
    {"currency_code": "GBP", "change_rate_to_eur": 1.1700, "date_rate": "2026-11-23"},
]

EDITIONS = [
    "Print Edition",
    "Digital & Print",
    "International Edition",
    "Special Issue",
    "Annual Edition",
]

BOOK_SHOPS = [
    "Decitre",
    "Gibert Joseph",
    "Fnac",
    "Librairie Passages",
    "Amazon",
    "Blackwell's",
    "Waterstones",
]

# Availability status of a copy (cf. sujet : on rack, issued to, lost, to be bought)
STATUS_ON_RACK = "ON_RACK"
STATUS_ISSUED = "ISSUED"
STATUS_LOST = "LOST"
STATUS_TO_BE_BOUGHT = "TO_BE_BOUGHT"

LOAN_DURATION_DAYS = 21


# Get Regular books
class DataGetter:
    """Allow API data retrieval and dumping on a JSON file. Should be used once to get initial data."""

    def __init__(self):
        pass

    def get_api_data(
        self,
        url: str,
        params: dict,
        entry: str | list[str],
        json_filepath: Path,
        force_reload: bool = False,
    ):
        """Get data from an API an dump it on a JSON file.

        Args:
            url (str): the URL to request
            params (dict): the params to feed the request with
            entry (str): the API response entry to dump
            json_filepath (str): the filepath to the JSON dump file.
            force_reload (bool): the option to force a new API request when data already exists. Default to False.
        """

        if json_filepath.exists() and not force_reload:
            print(
                "Data already fetched. Set force_reload to True to force a new API request."
            )
            return False

        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()

        keys = [entry] if isinstance(entry, str) else entry
        for key in keys:
            data = data[key]

        json_filepath.parent.mkdir(parents=True, exist_ok=True)
        with json_filepath.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

        print(f"Dumped data from {url} on {json_filepath}.")
        return True

    def clean_regular_books(self, json_filepath: Path):
        clean_regular_books = []

        with json_filepath.open("r", encoding="utf-8") as f:
            raw_regular_books = json.load(f)

        for book in raw_regular_books:
            year_of_publication = book.get("first_publish_year", None)
            publishers = book.get("publisher", [])
            title = book.get("title", None)
            subjects = book.get("subject", [])[:10]
            authors = book.get("author_name", [])[:4]
            valid_isbn = None
            for isbn in book.get("isbn", []):
                if len(isbn) == 13 and isbn.isdigit():
                    valid_isbn = isbn
                    break

            if valid_isbn and authors and publishers:
                clean_regular_books.append(
                    {
                        "title": title,
                        "year_of_publication": year_of_publication,
                        "ISBN": valid_isbn,
                        "authors": authors,
                        "publisher": publishers[0],
                        "edition": random.choice(EDITIONS),
                        "subjects": subjects,
                    }
                )

        with json_filepath.open("w", encoding="utf-8") as f:
            json.dump(clean_regular_books, f, indent=4, ensure_ascii=False)
        print("Succesfully cleaned regular books data.")

    def clean_periodics(self, json_filepath: Path):
        seen_volumes = set()
        clean_periodics = []

        with json_filepath.open("r", encoding="utf-8") as f:
            raw_periodics = json.load(f)

        for periodic in raw_periodics:
            review = periodic.get("display_name", None)
            publisher = periodic.get("host_organization_name", None)
            year_of_publication = periodic.get("first_publication_year")
            subjects = [t["display_name"] for t in periodic.get("topics", [])[:7]]
            subjects.append(periodic.get("topics")[0].get("field").get("display_name"))
            subjects.append(periodic.get("topics")[0].get("domain").get("display_name"))

            for _ in range(1, random.randint(1, 2)):
                vol = str(random.randint(1, 500))
                while (review, vol) in seen_volumes:
                    vol = str(random.randint(1, 500))
                seen_volumes.add((review, vol))

                clean_periodics.append(
                    {
                        "title": f"{review} - Vol. {vol}",
                        "year_of_publication": year_of_publication,
                        "volume_nb": vol,
                        "review": review,
                        "publisher": publisher,
                        "edition": random.choice(EDITIONS),
                        "subjects": subjects,
                    }
                )

        with json_filepath.open("w", encoding="utf-8") as f:
            json.dump(clean_periodics, f, indent=4, ensure_ascii=False)
        print("Succesfully cleaned regular books data.")

    def clean_scientific_reports(self, json_filepath: Path):
        clean_scientific_reports = []

        with json_filepath.open("r", encoding="utf-8") as f:
            raw_scientific_reports = json.load(f)

        for report in raw_scientific_reports:
            title = report.get("display_name", None)
            year_of_publication = report.get("publication_date", None).split("-")[0]
            raw_id = report.get("doi") or report.get("id")
            identification_nb = raw_id.split("/")[-1]
            authors = [
                a["author"]["display_name"] for a in report.get("authorships", [])
            ][:4]
            topics = report.get("primary_topic")

            subjects = []
            if topics:
                subjects = [topics["display_name"]]
                subjects.append(topics["subfield"]["display_name"])
                subjects.append(topics["field"]["display_name"])
                subjects.append(topics["domain"]["display_name"])

            clean_scientific_reports.append(
                {
                    "title": title,
                    "year_of_publication": year_of_publication,
                    "identification_nb": identification_nb,
                    "authors": authors,
                    "subjects": subjects,
                }
            )

        with json_filepath.open("w", encoding="utf-8") as f:
            json.dump(clean_scientific_reports, f, indent=4, ensure_ascii=False)
        print("Succesfully cleaned scientific reports data.")

    def clean_thesis(self, json_filepath: Path):
        clean_thesis = []

        with json_filepath.open("r", encoding="utf-8") as f:
            raw_thesis = json.load(f)

        for these in raw_thesis:
            author = (
                f"{these.get("authFirstName_s")[0]} {these.get("authLastName_s")[0]}"
            )
            identification_nb = these.get("nntId_s") or these.get("halId_s")
            clean_thesis.append(
                {
                    "title": these.get("title_s"),
                    "year_of_publication": these.get("producedDateY_i"),
                    "identification_nb": identification_nb,
                    "author": author,
                    "subjects": these.get("keyword_s"),
                }
            )

        with json_filepath.open("w", encoding="utf-8") as f:
            json.dump(clean_thesis, f, indent=4, ensure_ascii=False)
        print("Succesfully cleaned thesis data.")


class FakeDataBuilder(Faker):
    """Gives methods to generated fake data."""

    def __init__(self, use_weighting: bool = False, country_code: str = "fr_FR"):
        super().__init__(use_weighting=use_weighting, locale=country_code)

    def generate_users(self, nb_names: int = 10):
        users = []
        for _ in range(nb_names):
            users.append(
                {
                    "mail_address": self.unique.email(),
                    "first_name": self.first_name(),
                    "last_name": self.last_name(),
                }
            )
        return users


class DatabaseSeeder:
    def __init__(self):
        self.publishers_map = None
        self.authors_map = None
        self.access_map = None
        self.copies = None

    @staticmethod
    def _load_sql_query(path: Path | str) -> str:
        if isinstance(path, str):
            path = config.CODE_ROOT / path
        with path.open("r", encoding="utf-8") as f:
            return f.read()

    @staticmethod
    def _load_json(path: Path | str):
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return data

    def _seed_table(self, query_path: str | Path, params: list[tuple[str, str]]):
        query = self._load_sql_query(query_path)
        try:
            DatabaseManager.executemany_transactions(query=query, seq_of_params=params)
        except Exception as e:
            print("Error while loading labs data")
            raise e

    def seed_labs(self, labs: dict = LABS):
        self._seed_table("sql/02_seed_labs.sql", labs)
        print("Succesfully inserted labs data.")

    def seed_currencies(self, currencies: dict = CURRENCIES):
        self._seed_table("sql/03_seed_currencies.sql", currencies)
        print("Succesfully inserted currencies data.")

    def seed_authors(self):
        unique_authors = set()

        for filepath in (config.json_regular_books, config.json_scientific_reports):
            if filepath.exists():
                data = self._load_json(filepath)
                for item in data:
                    for full_name in item.get("authors", []):
                        parts = full_name.strip().rsplit(" ", 1)
                        first_name = parts[0] if len(parts) == 2 else ""
                        last_name = parts[-1]
                        unique_authors.add((first_name, last_name))

        if config.json_thesis.exists():
            data = self._load_json(config.json_thesis)
            for thesis in data:
                parts = thesis["author"].strip().rsplit(" ", 1)
                unique_authors.add((parts[0] if len(parts) == 2 else "", parts[-1]))

        params = [
            {"first_name": first, "last_name": last} for first, last in unique_authors
        ]
        self._seed_table("sql/04_seed_authors.sql", params)
        print("Succesfully inserted authors data.")

    def seed_publishers(self):
        unique_publishers = set()

        for filepath in (config.json_regular_books, config.json_periodics):
            if filepath.exists():
                data = self._load_json(filepath)
                for item in data:
                    if item.get("publisher") and item["publisher"].strip():
                        unique_publishers.add(item["publisher"].strip())

        params = [{"name": name} for name in unique_publishers]
        self._seed_table("sql/05_seed_publishers.sql", params)
        print("Succesfully inserted publishers data.")

    def load_reference_maps(self):
        df_pubs = DatabaseManager.execute_transaction(
            "SELECT publisher_id, name FROM PUBLISHER;", verbose=True
        )
        self.publishers_map = dict(zip(df_pubs["name"], df_pubs["publisher_id"]))

        df_authors = DatabaseManager.execute_transaction(
            "SELECT author_id, first_name, last_name FROM AUTHORS;", verbose=True
        )
        self.authors_map = {
            (row["first_name"], row["last_name"]): int(row["author_id"])
            for _, row in df_authors.iterrows()
        }

    def seed_keywords(self):
        subjects = set()

        for filepath in (
            config.json_regular_books,
            config.json_periodics,
            config.json_scientific_reports,
            config.json_thesis,
        ):
            if filepath.exists():
                data = self._load_json(filepath)
                for item in data:
                    for subject in item.get("subjects") or []:
                        if subject:
                            clean_subject = subject.strip().lower()
                            subjects.add(clean_subject)

        params = [{"keyword": subject} for subject in subjects]
        self._seed_table("sql/06_seed_keywords.sql", params)
        print("Succesfully inserted keywords data.")

    def seed_categories(self):
        subjects = set()

        if config.json_regular_books.exists():
            data = self._load_json(config.json_regular_books)
            for item in data:
                for subject in item.get("subjects")[:4] or []:
                    if subject:
                        clean_subject = subject.strip().lower()
                        subjects.add(clean_subject)

        params = [{"category": subject} for subject in subjects]
        self._seed_table("sql/06b_seed_categories.sql", params)
        print("Succesfully inserted categories data.")

    def seed_regular_books(self):
        if not getattr(self, "publishers_map") or not getattr(self, "authors_map"):
            self.load_reference_maps()

        books = self._load_json(config.json_regular_books)

        q_pub = self._load_sql_query("sql/07_insert_publication.sql")
        q_book = self._load_sql_query("sql/08_insert_regular_book.sql")
        q_writes = self._load_sql_query("sql/09_insert_writes.sql")
        q_indexes = self._load_sql_query("sql/10_insert_indexes.sql")
        q_categorizes = self._load_sql_query("sql/10b_insert_categorizes.sql")

        for book in books:
            raw_pub = book.get("publisher")
            clean_pub = raw_pub.strip() if raw_pub else None
            publisher_id = (
                int(self.publishers_map[clean_pub])
                if clean_pub in self.publishers_map
                else None
            )

            # 1. Insertion dans PUBLICATION -> récupère directement publication_id
            publication_id = DatabaseManager.execute_transaction(
                query=q_pub,
                params={
                    "title": book["title"],
                    "year_of_publication": book["year_of_publication"],
                },
                return_last_id=True,
            )

            # 2. Insertion dans REGULAR_BOOKS
            DatabaseManager.execute_transaction(
                query=q_book,
                params={
                    "publication_id": publication_id,
                    "edition": book["edition"],
                    "ISBN": book["ISBN"],
                    "publisher_id": publisher_id,
                },
            )

            # 3. Insertion dans WRITES (1 à 4 auteurs)
            writes_params = []
            for full_name in book["authors"]:
                parts = full_name.strip().rsplit(" ", 1)
                first_name = parts[0] if len(parts) == 2 else ""
                last_name = parts[-1]
                author_id = self.authors_map[(first_name, last_name)]
                writes_params.append(
                    {
                        "publication_id": publication_id,
                        "author_id": author_id,
                    }
                )
            DatabaseManager.executemany_transactions(q_writes, writes_params)

            # 4. Insertion dans INDEXES (mots-clés / sujets)
            if book.get("subjects"):
                indexes_params = [
                    {"publication_id": publication_id, "keyword": kw.strip().lower()}
                    for kw in set(book["subjects"])
                ]
                DatabaseManager.executemany_transactions(q_indexes, indexes_params)

            # 5. Insertion dans CATEGORIZES (catégories)
            if book.get("subjects"):
                cate_params = [
                    {"publication_id": publication_id, "category": kw.strip().lower()}
                    for kw in set(book["subjects"][:4])
                ]
                DatabaseManager.executemany_transactions(q_categorizes, cate_params)

        print(f"Successfully inserted {len(books)} regular books.")

    def seed_periodics(self):
        if not getattr(self, "publishers_map") or not getattr(self, "authors_map"):
            self.load_reference_maps()

        q_pub = self._load_sql_query("sql/07_insert_publication.sql")
        q_per = self._load_sql_query("sql/11_insert_periodics.sql")

        books = self._load_json(config.json_periodics)
        for book in books:
            raw_pub = book.get("publisher")
            clean_pub = raw_pub.strip() if raw_pub else None
            publisher_id = (
                int(self.publishers_map[clean_pub])
                if clean_pub in self.publishers_map
                else None
            )

            publication_id = DatabaseManager.execute_transaction(
                query=q_pub,
                params={
                    "title": book["title"],
                    "year_of_publication": book["year_of_publication"],
                },
                return_last_id=True,
            )

            DatabaseManager.execute_transaction(
                query=q_per,
                params={
                    "publication_id": publication_id,
                    "edition": book["edition"],
                    "volume_nb": book["volume_nb"],
                    "review": book["review"],
                    "publisher_id": publisher_id,
                },
            )

        print(f"Succesfully inserted {len(books)} periodics.")

    def seed_scientific_reports(self):
        if not getattr(self, "publishers_map") or not getattr(self, "authors_map"):
            self.load_reference_maps()

        q_pub = self._load_sql_query("sql/07_insert_publication.sql")
        q_rep = self._load_sql_query("sql/12_insert_scientific_reports.sql")
        q_contribution = self._load_sql_query("sql/14_insert_contribution.sql")

        reports = self._load_json(config.json_scientific_reports)
        for report in reports:
            publication_id = DatabaseManager.execute_transaction(
                query=q_pub,
                params={
                    "title": report["title"],
                    "year_of_publication": report["year_of_publication"],
                },
                return_last_id=True,
            )

            DatabaseManager.execute_transaction(
                query=q_rep,
                params={
                    "publication_id": publication_id,
                    "identification_nb": report["identification_nb"],
                },
            )

            contribution_params = []
            for author in report["authors"]:
                parts = author.strip().rsplit(" ", 1)
                first_name = parts[0] if len(parts) == 2 else ""
                last_name = parts[-1]
                author_id = self.authors_map[(first_name, last_name)]
                contribution_params.append(
                    {
                        "publication_id": publication_id,
                        "author_id": author_id,
                    }
                )
            DatabaseManager.executemany_transactions(
                q_contribution, contribution_params
            )

        print(f"Succesfully inserted {len(reports)} scientific reports.")

    def seed_thesis(self):
        if not getattr(self, "publishers_map") or not getattr(self, "authors_map"):
            self.load_reference_maps()

        q_pub = self._load_sql_query("sql/07_insert_publication.sql")
        q_thesis = self._load_sql_query("sql/13_insert_thesis.sql")

        thesis = self._load_json(config.json_thesis)
        for these in thesis:
            publication_id = DatabaseManager.execute_transaction(
                query=q_pub,
                params={
                    "title": these["title"][0],
                    "year_of_publication": these["year_of_publication"],
                },
                return_last_id=True,
            )

            parts = these["author"].strip().rsplit(" ", 1)
            first_name = parts[0] if len(parts) == 2 else ""
            last_name = parts[-1]
            author_id = self.authors_map[(first_name, last_name)]
            DatabaseManager.execute_transaction(
                query=q_thesis,
                params={
                    "publication_id": publication_id,
                    "identification_nb": these["identification_nb"],
                    "author_id": author_id,
                },
            )

        print(f"Succesfully inserted {len(thesis)} thesis.")

    def seed_users(self, n_users: int = 100):
        faker = FakeDataBuilder()
        users = faker.generate_users(n_users)
        self._seed_table("sql/15_seed_users.sql", users)
        print("Succesfully inserted users data.")

    def load_access_map(self):
        """Build {lab_id: [mail_address, ...]} from GIVES_ACCESS."""
        df_access = DatabaseManager.execute_transaction(
            "SELECT lab_id, mail_address FROM GIVES_ACCESS;", verbose=True
        )
        self.access_map = {}
        for _, row in df_access.iterrows():
            self.access_map.setdefault(int(row["lab_id"]), []).append(
                row["mail_address"]
            )

    def load_copies(self):
        df_copies = DatabaseManager.execute_transaction(
            "SELECT publication_id, lab_id, status FROM COPIES;", verbose=True
        )
        self.copies = [
            {
                "publication_id": int(row["publication_id"]),
                "lab_id": int(row["lab_id"]),
                "status": row["status"],
            }
            for _, row in df_copies.iterrows()
        ]

    def seed_gives_access(self, min_labs: int = 1, max_labs: int = 3):
        """Each user is authorized by 1 to 3 labs."""
        df_users = DatabaseManager.execute_transaction(
            "SELECT mail_address FROM USERS;", verbose=True
        )
        df_labs = DatabaseManager.execute_transaction(
            "SELECT lab_id FROM LAB;", verbose=True
        )
        lab_ids = [int(lab_id) for lab_id in df_labs["lab_id"]]

        params = []
        self.access_map = {}
        for mail_address in df_users["mail_address"]:
            nb_labs = random.randint(min_labs, min(max_labs, len(lab_ids)))
            for lab_id in random.sample(lab_ids, nb_labs):
                params.append({"lab_id": lab_id, "mail_address": mail_address})
                self.access_map.setdefault(lab_id, []).append(mail_address)

        self._seed_table("sql/16_insert_gives_access.sql", params)
        print("Succesfully inserted gives_access data.")

    def seed_is_interested_by(self, min_keywords: int = 2, max_keywords: int = 5):
        """Each user is interested by 2 to 5 keywords."""
        df_users = DatabaseManager.execute_transaction(
            "SELECT mail_address FROM USERS;", verbose=True
        )
        df_keywords = DatabaseManager.execute_transaction(
            "SELECT keyword FROM KEYWORDS;", verbose=True
        )
        keywords = list(df_keywords["keyword"])

        params = []
        for mail_address in df_users["mail_address"]:
            nb_keywords = random.randint(min_keywords, min(max_keywords, len(keywords)))
            for keyword in random.sample(keywords, nb_keywords):
                params.append({"keyword": keyword, "mail_address": mail_address})

        self._seed_table("sql/17_insert_is_interested_by.sql", params)
        print("Succesfully inserted is_interested_by data.")

    def seed_copies(
        self,
        copy_rate: float = 0.25,
        to_be_bought_rate: float = 0.05,
        issued_rate: float = 0.15,
        lost_rate: float = 0.05,
    ):
        """
        Each publication has one copy in an owner lab, plus a copy in each other
        lab with probability copy_rate (only one copy per lab, cf. sujet).
        Book shop / price / currency only for regular books and periodics.
        """
        if not self.access_map:
            self.load_access_map()

        df_labs = DatabaseManager.execute_transaction(
            "SELECT lab_id FROM LAB;", verbose=True
        )
        lab_ids = [int(lab_id) for lab_id in df_labs["lab_id"]]
        currency_codes = [currency["currency_code"] for currency in CURRENCIES]

        df_pubs = DatabaseManager.execute_transaction(
            """
            SELECT p.publication_id,
                   (rb.publication_id IS NOT NULL OR pe.publication_id IS NOT NULL) AS is_bought
            FROM PUBLICATION p
            LEFT JOIN REGULAR_BOOKS rb ON rb.publication_id = p.publication_id
            LEFT JOIN PERIODICS pe ON pe.publication_id = p.publication_id;
            """,
            verbose=True,
        )

        copies = []
        for _, pub in df_pubs.iterrows():
            publication_id = int(pub["publication_id"])
            is_bought = bool(pub["is_bought"])

            owner_lab = random.choice(lab_ids)
            labs = [owner_lab] + [
                lab_id
                for lab_id in lab_ids
                if lab_id != owner_lab and random.random() < copy_rate
            ]

            for lab_id in labs:
                # A copy can only be issued if a user has access to its lab
                can_be_issued = bool(self.access_map.get(lab_id))
                draw = random.random()
                if draw < to_be_bought_rate:
                    status = STATUS_TO_BE_BOUGHT
                elif draw < to_be_bought_rate + issued_rate and can_be_issued:
                    status = STATUS_ISSUED
                elif draw < to_be_bought_rate + issued_rate + lost_rate:
                    status = STATUS_LOST
                else:
                    status = STATUS_ON_RACK

                copies.append(
                    {
                        "publication_id": publication_id,
                        "lab_id": lab_id,
                        "status": status,
                        "book_shop": random.choice(BOOK_SHOPS) if is_bought else None,
                        "price": (
                            round(random.uniform(15, 120), 2) if is_bought else None
                        ),
                        "currency_code": (
                            random.choice(currency_codes) if is_bought else None
                        ),
                    }
                )

        # Forced case for query 5: one publication owned by >= 2 labs
        # whose copies are ALL currently issued.
        copies_by_pub = {}
        for copy in copies:
            copies_by_pub.setdefault(copy["publication_id"], []).append(copy)
        for pub_copies in copies_by_pub.values():
            if len(pub_copies) >= 2 and all(
                self.access_map.get(copy["lab_id"])
                and copy["status"] != STATUS_TO_BE_BOUGHT
                for copy in pub_copies
            ):
                for copy in pub_copies:
                    copy["status"] = STATUS_ISSUED
                break

        self.copies = copies
        self._seed_table("sql/18_insert_copies.sql", copies)
        print(f"Succesfully inserted {len(copies)} copies.")

    def seed_issues(self, max_past_issues: int = 3):
        """
        Past issues (returned) for every copy already bought, plus one current
        issue (effective_return_date = NULL) for every ISSUED copy.
        A user only borrows copies from labs that give him access.
        """
        if not self.access_map:
            self.load_access_map()
        if not self.copies:
            self.load_copies()

        today = date.today()
        params = []

        for copy in self.copies:
            borrowers = self.access_map.get(copy["lab_id"], [])
            if not borrowers or copy["status"] == STATUS_TO_BE_BOUGHT:
                continue

            # 1. Past issues, chronological and non overlapping, ended > 40 days ago
            last_date = today - timedelta(days=365)
            for _ in range(random.randint(0, max_past_issues)):
                issue_date = last_date + timedelta(days=random.randint(1, 60))
                effective_return_date = issue_date + timedelta(
                    days=random.randint(3, 30)
                )
                if effective_return_date >= today - timedelta(days=40):
                    break
                params.append(
                    {
                        "issue_date": issue_date,
                        "return_date": issue_date + timedelta(days=LOAN_DURATION_DAYS),
                        "effective_return_date": effective_return_date,
                        "publication_id": copy["publication_id"],
                        "lab_id": copy["lab_id"],
                        "mail_address": random.choice(borrowers),
                    }
                )
                last_date = effective_return_date

            # 2. Current issue (some are late: issued up to 35 days ago)
            if copy["status"] == STATUS_ISSUED:
                issue_date = today - timedelta(days=random.randint(0, 35))
                params.append(
                    {
                        "issue_date": issue_date,
                        "return_date": issue_date + timedelta(days=LOAN_DURATION_DAYS),
                        "effective_return_date": None,
                        "publication_id": copy["publication_id"],
                        "lab_id": copy["lab_id"],
                        "mail_address": random.choice(borrowers),
                    }
                )

        self._seed_table("sql/19_insert_issues.sql", params)
        print(f"Succesfully inserted {len(params)} issues.")

    def seed_propositions(self):
        """Each TO_BE_BOUGHT copy has been proposed by a user of its lab."""
        if not self.access_map:
            self.load_access_map()
        if not self.copies:
            self.load_copies()

        today = date.today()
        all_users = [mail for mails in self.access_map.values() for mail in mails]

        params = []
        for copy in self.copies:
            if copy["status"] != STATUS_TO_BE_BOUGHT:
                continue
            proposers = self.access_map.get(copy["lab_id"]) or all_users
            params.append(
                {
                    "proposition_date": today - timedelta(days=random.randint(1, 90)),
                    "publication_id": copy["publication_id"],
                    "lab_id": copy["lab_id"],
                    "mail_address": random.choice(proposers),
                }
            )

        self._seed_table("sql/20_insert_proposition.sql", params)
        print(f"Succesfully inserted {len(params)} propositions.")


def make_api_requests(force_reload: bool = False):
    """Make API requests to fetch publications data"""
    getter = DataGetter()
    if getter.get_api_data(
        url="https://api.archives-ouvertes.fr/search",
        params={
            "q": "docType_s:THESE",
            "wt": "json",
            "rows": 100,
            "fl": "title_s,authFirstName_s,authLastName_s,producedDateY_i,halId_s,nntId_s,keyword_s",
        },
        entry=["response", "docs"],
        json_filepath=config.json_thesis,
        force_reload=force_reload,
    ):
        getter.clean_thesis(config.json_thesis)

    if getter.get_api_data(
        url="https://openlibrary.org/search.json",
        params={
            "q": "science",
            "limit": 100,
            "fields": "title,author_name,first_publish_year,isbn,publisher,subject",
        },
        entry="docs",
        json_filepath=config.json_regular_books,
        force_reload=force_reload,
    ):
        getter.clean_regular_books(config.json_regular_books)

    if getter.get_api_data(
        url="https://api.openalex.org/sources",
        params={
            "filter": "type:journal",
            "per-page": 100,
            "select": "display_name,host_organization_name,first_publication_year,last_publication_year,topics",
            "api_key": config.OPENALEX_API_KEY,
        },
        entry="results",
        json_filepath=config.json_periodics,
        force_reload=force_reload,
    ):
        getter.clean_periodics(config.json_periodics)

    if getter.get_api_data(
        url="https://api.openalex.org/works",
        params={
            "filter": "type:report,authors_count:>0",
            "per-page": 100,
            "select": "id,doi,authorships,display_name,publication_date,primary_topic",
        },
        entry="results",
        json_filepath=config.json_scientific_reports,
        force_reload=force_reload,
    ):
        getter.clean_scientific_reports(config.json_scientific_reports)


def seed_database(force_reload: bool = False):
    """Insert all data on the database."""
    if not force_reload:
        print("Data not updated. Set force_reload to True to update database content.")
        return
    DatabaseManager.reset_database()
    print("Inserting data ...")
    seeder = DatabaseSeeder()

    seeder.seed_labs()
    seeder.seed_currencies()
    seeder.seed_publishers()
    seeder.seed_keywords()
    seeder.seed_categories()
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


if __name__ == "__main__":

    # fake = FakeDataBuilder()
    # users = fake.generate_users(50)
    # print(users)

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

    # getter.get_api_data(
    #     url="https://openlibrary.org/search.json",
    #     params={
    #         "q": "science",
    #         "limit": 100,
    #         "fields": "title,author_name,first_publish_year,isbn,publisher,subject",
    #     },
    #     entry="docs",
    #     json_filepath=config.json_regular_books,
    # )

    # getter.clean_regular_books(config.json_regular_books)
    # getter.clean_periodics(config.json_periodics)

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
    #         "filter": "type:report,authors_count:>0",
    #         "per-page": 100,
    #         "select": "id,doi,authorships,display_name,publication_date,primary_topic",
    #     },
    #     entry="results",
    #     json_filepath=config.json_scientific_reports,
    # )
