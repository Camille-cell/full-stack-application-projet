"""Données de démonstration : comptes utilisateurs, objets et réservations.

Lancé automatiquement par le service `migrate` après `alembic upgrade head`.
Le script est idempotent : si les comptes de démonstration existent déjà,
il ne fait rien. Désactivable avec SEED_DEMO_DATA=false dans le fichier .env.
"""
import os
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import Item, Reservation, User

DEMO_PASSWORD = "GearShare-Demo-2026"

DEMO_USERS = [
    ("alice@gearshare.dev", "Alice"),
    ("bob@gearshare.dev", "Bob"),
    ("camille@gearshare.dev", "Camille"),
]

# (propriétaire, titre, description, tarif par jour)
DEMO_ITEMS = [
    ("alice@gearshare.dev", "Perceuse sans fil", "Perceuse-visseuse 18 V avec deux batteries.", "8.00"),
    ("alice@gearshare.dev", "Tente 4 places", "Tente de camping familiale, montage en 10 minutes.", "15.00"),
    ("bob@gearshare.dev", "Vélo de ville", "Vélo adulte avec antivol et panier.", "10.00"),
    ("bob@gearshare.dev", "Enceinte Bluetooth", "Enceinte portable étanche, 12 h d'autonomie.", "6.50"),
    ("camille@gearshare.dev", "Appareil photo reflex", "Boîtier reflex avec objectif 18-55 mm.", "20.00"),
    ("camille@gearshare.dev", "Table de ping-pong", "Table pliable avec raquettes et balles.", "12.00"),
]


def seed() -> None:
    if os.environ.get("SEED_DEMO_DATA", "true").lower() != "true":
        print("[seed] SEED_DEMO_DATA désactivé : aucune donnée créée.")
        return

    with SessionLocal() as db:
        existing = db.scalar(select(User).where(User.email == DEMO_USERS[0][0]))
        if existing is not None:
            print("[seed] Données de démonstration déjà présentes : rien à faire.")
            return

        password_hash = hash_password(DEMO_PASSWORD)
        users = {
            email: User(email=email, password_hash=password_hash, display_name=name)
            for email, name in DEMO_USERS
        }
        db.add_all(users.values())
        db.flush()

        items = {}
        for owner_email, titre, description, tarif in DEMO_ITEMS:
            item = Item(
                owner_id=users[owner_email].id,
                titre=titre,
                description=description,
                tarif_jour=Decimal(tarif),
                disponible=True,
            )
            db.add(item)
            items[titre] = item
        db.flush()

        today = date.today()
        db.add_all(
            [
                # Réservation à venir : Bob emprunte la perceuse d'Alice.
                Reservation(
                    item_id=items["Perceuse sans fil"].id,
                    borrower_id=users["bob@gearshare.dev"].id,
                    date_debut=today + timedelta(days=2),
                    date_fin=today + timedelta(days=5),
                    statut="active",
                ),
                # Réservation terminée : Alice a emprunté le vélo de Bob.
                Reservation(
                    item_id=items["Vélo de ville"].id,
                    borrower_id=users["alice@gearshare.dev"].id,
                    date_debut=today - timedelta(days=10),
                    date_fin=today - timedelta(days=7),
                    statut="terminee",
                    terminee_at=datetime.now(timezone.utc) - timedelta(days=7),
                ),
            ]
        )
        db.commit()

    print("[seed] Données de démonstration créées :")
    for email, _ in DEMO_USERS:
        print(f"[seed]   {email} / {DEMO_PASSWORD}")


if __name__ == "__main__":
    seed()
