INSERT INTO CURRENCY(currency_code, change_rate_to_eur, date_rate)
VALUES (%(currency_code)s, %(change_rate_to_eur)s, %(date_rate)s)
ON DUPLICATE KEY UPDATE
    change_rate_to_eur = VALUES(change_rate_to_eur),
    date_rate = VALUES(date_rate);