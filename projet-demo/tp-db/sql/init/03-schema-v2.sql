-- sql/init/03-schema-v2.sql

CREATE TABLE avis (
    id BIGSERIAL PRIMARY KEY,

    reservation_id BIGINT NOT NULL,
    note INTEGER NOT NULL,
    commentaire TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT avis_reservation_fk
        FOREIGN KEY (reservation_id)
        REFERENCES reservations(id)
        ON DELETE CASCADE,

    CONSTRAINT avis_note_valide
        CHECK (note BETWEEN 1 AND 5),

    CONSTRAINT avis_reservation_unique
        UNIQUE (reservation_id)
);

CREATE TABLE tags (
    id BIGSERIAL PRIMARY KEY,

    libelle VARCHAR(50) NOT NULL,

    CONSTRAINT tags_libelle_unique
        UNIQUE (libelle),

    CONSTRAINT tags_libelle_minuscules
        CHECK (libelle = lower(libelle))
);

CREATE TABLE item_tags (
    item_id BIGINT NOT NULL,
    tag_id BIGINT NOT NULL,

    CONSTRAINT item_tags_pk
        PRIMARY KEY (item_id, tag_id),

    CONSTRAINT item_tags_item_fk
        FOREIGN KEY (item_id)
        REFERENCES items(id)
        ON DELETE CASCADE,

    CONSTRAINT item_tags_tag_fk
        FOREIGN KEY (tag_id)
        REFERENCES tags(id)
        ON DELETE CASCADE
);

CREATE INDEX idx_avis_reservation_id
    ON avis(reservation_id);

CREATE INDEX idx_item_tags_item_id
    ON item_tags(item_id);

CREATE INDEX idx_item_tags_tag_id
    ON item_tags(tag_id);

CREATE INDEX idx_reservations_item_id
    ON reservations(item_id);

CREATE INDEX idx_reservations_borrower_id
    ON reservations(borrower_id);

CREATE EXTENSION IF NOT EXISTS btree_gist;

ALTER TABLE reservations
ADD CONSTRAINT reservations_pas_de_chevauchement
EXCLUDE USING gist (
    item_id WITH =,
    daterange(date_debut, date_fin, '[)') WITH &&
)
WHERE (statut = 'active');