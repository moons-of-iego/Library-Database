USE library_project_mod;

-- =============================================================================
-- 1. V_REGULAR_BOOKS : Fiche complète des livres
-- =============================================================================
CREATE OR REPLACE VIEW V_REGULAR_BOOKS AS
SELECT
    p.publication_id,
    p.title,
    p.year_of_publication,
    rb.ISBN,
    rb.edition,
    pub.publisher_id,
    pub.name AS publisher_name,
    GROUP_CONCAT(
        CONCAT(a.first_name, ' ', a.last_name)
        ORDER BY a.last_name SEPARATOR ', '
    ) AS authors
FROM PUBLICATION p
JOIN REGULAR_BOOKS rb ON p.publication_id = rb.publication_id
LEFT JOIN PUBLISHER pub ON rb.publisher_id = pub.publisher_id
LEFT JOIN WRITES w ON rb.publication_id = w.publication_id
LEFT JOIN AUTHORS a ON w.author_id = a.author_id
GROUP BY
    p.publication_id,
    p.title,
    p.year_of_publication,
    rb.ISBN,
    rb.edition,
    pub.publisher_id,
    pub.name;

-- =============================================================================
-- 2. V_ALL_PUBLICATIONS : Catalogue unifié des 4 types de documents
-- =============================================================================
CREATE OR REPLACE VIEW V_ALL_PUBLICATIONS AS
SELECT
    p.publication_id,
    p.title,
    p.year_of_publication,
    'Book' AS pub_type,
    rb.ISBN AS reference_id
FROM PUBLICATION p
JOIN REGULAR_BOOKS rb ON p.publication_id = rb.publication_id

UNION ALL

SELECT
    p.publication_id,
    p.title,
    p.year_of_publication,
    'Periodic' AS pub_type,
    CONCAT(per.review, ' - Vol. ', per.volume_nb) AS reference_id
FROM PUBLICATION p
JOIN PERIODICS per ON p.publication_id = per.publication_id

UNION ALL

SELECT
    p.publication_id,
    p.title,
    p.year_of_publication,
    'Thesis' AS pub_type,
    et.identification_nb AS reference_id
FROM PUBLICATION p
JOIN ECL_THESIS et ON p.publication_id = et.publication_id

UNION ALL

SELECT
    p.publication_id,
    p.title,
    p.year_of_publication,
    'Report' AS pub_type,
    sr.identification_nb AS reference_id
FROM PUBLICATION p
JOIN SCIENTIFIC_REPORT sr ON p.publication_id = sr.publication_id;

-- =============================================================================
-- 3. V_COPIES_VALUATION : Inventaire et valorisation en euros par laboratoire
-- =============================================================================
CREATE OR REPLACE VIEW V_COPIES_VALUATION AS
SELECT
    c.publication_id,
    ap.title,
    ap.year_of_publication,
    ap.pub_type,
    c.lab_id,
    l.name AS lab_name,
    c.status,
    c.book_shop,
    c.price AS original_price,
    c.currency_code,
    cur.change_rate_to_eur,
    ROUND(COALESCE(c.price * cur.change_rate_to_eur, 0), 2) AS price_eur
FROM COPIES c
JOIN V_ALL_PUBLICATIONS ap ON c.publication_id = ap.publication_id
JOIN LAB l ON c.lab_id = l.lab_id
LEFT JOIN CURRENCY cur ON c.currency_code = cur.currency_code;

-- =============================================================================
-- 4. V_ACTIVE_ISSUES : Emprunts en cours et détection des retards
-- =============================================================================
CREATE OR REPLACE VIEW V_ACTIVE_ISSUES AS
SELECT
    i.issue_id,
    i.issue_date,
    i.return_date,
    (CURDATE() > i.return_date) AS is_overdue,
    i.publication_id,
    p.title,
    i.lab_id,
    l.name AS lab_name,
    i.mail_address,
    CONCAT(u.first_name, ' ', u.last_name) AS borrower_name
FROM ISSUES i
JOIN PUBLICATION p ON i.publication_id = p.publication_id
JOIN LAB l ON i.lab_id = l.lab_id
JOIN USERS u ON i.mail_address = u.mail_address
WHERE i.effective_return_date IS NULL;

-- =============================================================================
-- 5. V_USER_CATALOGUE : Vue publique lecteurs (contrôle d'accès / confidentialité)
-- =============================================================================
CREATE OR REPLACE VIEW V_USER_CATALOGUE AS
SELECT
    ap.publication_id,
    ap.title,
    ap.year_of_publication,
    ap.pub_type,
    ap.reference_id,
    c.lab_id,
    l.name AS lab_name,
    c.status
FROM V_ALL_PUBLICATIONS ap
JOIN COPIES c ON ap.publication_id = c.publication_id
JOIN LAB l ON c.lab_id = l.lab_id;

-- =============================================================================
-- 6. V_PROPOSITIONS_SUMMARY : Agrégation des propositions pour prioriser les achats
-- =============================================================================
CREATE OR REPLACE VIEW V_PROPOSITIONS_SUMMARY AS
SELECT
    pr.publication_id,
    ap.title,
    ap.pub_type,
    pr.lab_id,
    l.name AS lab_name,
    c.status,
    COUNT(pr.proposition_id) AS nb_propositions,
    MAX(pr.proposition_date) AS last_proposition_date
FROM PROPOSITION pr
JOIN V_ALL_PUBLICATIONS ap ON pr.publication_id = ap.publication_id
JOIN LAB l ON pr.lab_id = l.lab_id
JOIN COPIES c ON pr.publication_id = c.publication_id AND pr.lab_id = c.lab_id
GROUP BY
    pr.publication_id,
    ap.title,
    ap.pub_type,
    pr.lab_id,
    l.name,
    c.status;