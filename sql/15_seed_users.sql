INSERT INTO USERS(mail_address, first_name, last_name)
VALUES(%(mail_address)s, %(first_name)s, %(last_name)s)
ON DUPLICATE KEY UPDATE
    mail_address = VALUES(mail_address),
    first_name = VALUES(first_name),
    last_name = VALUES(last_name);