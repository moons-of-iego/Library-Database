INSERT INTO SCIENTIFIC_REPORT(publication_id, identification_nb)
VALUES(%(publication_id)s, %(identification_nb)s)
ON DUPLICATE KEY UPDATE
    publication_id = VALUES(publication_id),
    identification_nb = VALUES(identification_nb);