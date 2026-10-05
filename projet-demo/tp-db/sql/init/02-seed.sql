INSERT INTO users (email, password_hash, display_name) VALUES
    ('alice@esiee.fr', '$pbkdf2-sha256$...', 'Alice'),
    ('bob@esiee.fr',   '$pbkdf2-sha256$...', 'Bob'),
    ('chloe@esiee.fr', '$pbkdf2-sha256$...', 'Chloé');

INSERT INTO items (owner_id, titre, tarif_jour, description) VALUES
    (1, 'Vélo de ville',    8.50, 'Cadre alu, panier avant'),
    (1, 'Perceuse',          5.00, 'Avec jeu de mèches'),
    (2, 'Tente 2 places',   12.00, '(aucune)'),
    (2, 'Appareil photo',   20.00, 'Reflex + objectif 50mm');

INSERT INTO reservations (item_id, borrower_id, date_debut, date_fin, statut) VALUES
    (1, 2, '2026-09-01', '2026-09-05', 'terminee'),
    (2, 1, '2026-09-10', '2026-09-12', 'active'),
    (3, 3, '2026-09-15', '2026-09-20', 'active');