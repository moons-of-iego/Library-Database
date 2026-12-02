INSERT INTO COPIES(publication_id, lab_id, status, book_shop, price, currency_code)
VALUES(%(publication_id)s, %(lab_id)s, %(status)s, %(book_shop)s, %(price)s, %(currency_code)s)
ON DUPLICATE KEY UPDATE
    status = VALUES(status),
    book_shop = VALUES(book_shop),
    price = VALUES(price),
    currency_code = VALUES(currency_code);