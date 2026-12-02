INSERT INTO PUBLICATION(title, year_of_publication)
VALUES(%(title)s, %(year_of_publication)s)
ON DUPLICATE KEY UPDATE
    title = VALUES(title),
    year_of_publication = VALUES(year_of_publication);
