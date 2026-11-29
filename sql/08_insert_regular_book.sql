INSERT INTO REGULAR_BOOKS(publication_id, edition, ISBN, publisher_id)
VALUES (%(publication_id)s, %(edition)s, %(ISBN)s, %(publisher_id)s)
ON DUPLICATE KEY UPDATE 
    publication_id = VALUES(publication_id),
    edition = VALUES(edition),
    ISBN = VALUES(ISBN),
    publisher_id = VALUES(publisher_id);
