INSERT INTO CATEGORIZES(category, publication_id)
VALUES(%(category)s, %(publication_id)s)
ON DUPLICATE KEY UPDATE
    category = VALUES(category),
    publication_id = VALUES(publication_id);