INSERT INTO CONTRIBUTES_TO(publication_id, author_id)
VALUES(%(publication_id)s, %(author_id)s)
ON DUPLICATE KEY UPDATE
    publication_id = VALUES(publication_id),
    author_id = VALUES(author_id);