INSERT INTO LAB (lab_id, name)
VALUES (%(lab_id)s, %(name)s)
ON DUPLICATE KEY UPDATE
    name = VALUES(name);