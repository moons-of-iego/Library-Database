INSERT INTO PERIODICS(publication_id, edition, volume_nb, review, publisher_id)
VALUES (%(publication_id)s, %(edition)s, %(volume_nb)s, %(review)s, %(publisher_id)s)
ON DUPLICATE KEY UPDATE
    publication_id = VALUES(publication_id),
    edition = VALUES(edition),
    volume_nb = VALUES(volume_nb),
    review = VALUES(review),
    publisher_id = VALUES(publisher_id);