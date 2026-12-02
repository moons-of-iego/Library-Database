INSERT INTO IS_INTERESTED_BY(keyword, mail_address)
VALUES(%(keyword)s, %(mail_address)s)
ON DUPLICATE KEY UPDATE
    keyword = VALUES(keyword),
    mail_address = VALUES(mail_address);