INSERT INTO AUTHORS(first_name, last_name)
VALUES (%(first_name)s, %(last_name)s)
ON DUPLICATE KEY UPDATE
    first_name = VALUES(first_name),
    last_name = VALUES(last_name);