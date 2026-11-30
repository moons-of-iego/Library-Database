INSERT INTO ECL_THESIS(publication_id, identification_nb, author_id)
VALUES(%(publication_id)s, %(identification_nb)s, %(author_id)s)
ON DUPLICATE KEY UPDATE
    publication_id = VALUES(publication_id),
    identification_nb = VALUES(identification_nb),
    author_id = VALUES(author_id);