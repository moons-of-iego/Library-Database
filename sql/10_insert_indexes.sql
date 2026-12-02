INSERT INTO INDICES(keyword, publication_id)
VALUES(%(keyword)s, %(publication_id)s)
ON DUPLICATE KEY UPDATE
    keyword = VALUES(keyword),
    publication_id = VALUES(publication_id);