INSERT INTO GIVES_ACCESS(lab_id, mail_address)
VALUES(%(lab_id)s, %(mail_address)s)
ON DUPLICATE KEY UPDATE
    lab_id = VALUES(lab_id),
    mail_address = VALUES(mail_address);