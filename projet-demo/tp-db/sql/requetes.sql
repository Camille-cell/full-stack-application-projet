SELECT id, titre, tarif_jour
FROM items
WHERE disponible = TRUE
  AND tarif_jour < 10.00
ORDER BY tarif_jour ASC;
-- id |     titre     | tarif_jour
----+---------------+------------
-- 2 | Perceuse      |       5.00
-- 1 | Vélo de ville |       8.50

SELECT id, titre, tarif_jour
FROM items
WHERE titre ILIKE '%vélo%';
-- id |     titre     | tarif_jour
----+---------------+------------
--  1 | Vélo de ville |       8.50

SELECT i.id, i.titre, i.tarif_jour, u.display_name AS proprietaire FROM  items as i 
JOIN users as u
 ON i.owner_id = u.id;

-- id |     titre      | tarif_jour | proprietaire
----+----------------+------------+--------------
--  1 | Vélo de ville  |       8.50 | Alice
--  2 | Perceuse       |       5.00 | Alice
--  3 | Tente 2 places |      12.00 | Bob
--  4 | Appareil photo |      20.00 | Bob

SELECT i.id,i.titre,COUNT(r.id) AS nb_reservations
FROM items AS i
LEFT JOIN reservations AS r
  ON i.id = r.item_id
GROUP BY i.id, i.titre
ORDER BY i.id;
-- id |     titre      | nb_reservations
----+----------------+-----------------
--  1 | Vélo de ville  |               1
--  2 | Perceuse       |               1
--  3 | Tente 2 places |               1
--  4 | Appareil photo |               0

SELECT u.id,
       u.display_name,
       COUNT(i.id) AS nb_items_publies,
       AVG(i.tarif_jour) AS tarif_moyen
FROM users AS u
JOIN items AS i
  ON u.id = i.owner_id
GROUP BY u.id, u.display_name;
-- id | display_name | nb_items_publies |     tarif_moyen
----+--------------+------------------+---------------------
--  2 | Bob          |                2 | 16.0000000000000000
--  1 | Alice        |                2 |  6.7500000000000000

SELECT r.id,
       i.titre,
       u.display_name AS emprunteur,
       r.date_debut,
       r.date_fin,
       r.statut
FROM reservations AS r
JOIN items AS i
  ON r.item_id = i.id
JOIN users AS u
  ON r.borrower_id = u.id
WHERE r.date_debut > '2026-09-01'
  AND r.statut = 'active';

 -- |     titre      | emprunteur | date_debut |  date_fin  | statut
----+----------------+------------+------------+------------+--------
--  2 | Perceuse       | Alice      | 2026-09-10 | 2026-09-12 | active
--  3 | Tente 2 places | Chloé      | 2026-09-15 | 2026-09-20 | active

select titre, tarif_jour from items
order by tarif_jour desc
limit 2
OFFSET 1;

--     titre      | tarif_jour
----------------+------------
-- Tente 2 places |      12.00
-- Vélo de ville  |       8.50

SELECT r.id,
       i.titre,
       i.tarif_jour,
       r.date_debut,
       r.date_fin,
       i.tarif_jour * (r.date_fin - r.date_debut) AS chiffre_affaires_potentiel
FROM reservations AS r
JOIN items AS i
  ON r.item_id = i.id
WHERE r.statut = 'active';

-- id |     titre      | tarif_jour | date_debut |  date_fin  | chiffre_affaires_potentiel
----+----------------+------------+------------+------------+----------------------------
--  2 | Perceuse       |       5.00 | 2026-09-10 | 2026-09-12 |                      10.00
--  3 | Tente 2 places |      12.00 | 2026-09-15 | 2026-09-20 |                      60.00