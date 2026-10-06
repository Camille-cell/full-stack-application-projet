--note > 5
INSERT INTO avis (reservation_id, note, commentaire)
VALUES (1, 6, 'Note impossible');

-- deux avis pour la même réservation
INSERT INTO avis (reservation_id, note, commentaire)
VALUES (1, 5, 'Premier avis');

INSERT INTO avis (reservation_id, note, commentaire)
VALUES (1, 4, 'Deuxième avis');

--deux tags avec le même libellé
INSERT INTO tags (libelle)
VALUES ('velo');

INSERT INTO tags (libelle)
VALUES ('velo');

-- avis sur une réservation inexistante
INSERT INTO avis (reservation_id, note, commentaire)
VALUES (9999, 5, 'Avis impossible');

-- reservations qui se chevauchent 
CONSTRAINT reservations_pas_de_chevauchement
EXCLUDE USING gist (
    item_id WITH =,
    daterange(date_debut, date_fin, '[)') WITH &&
)
WHERE (statut = 'active')