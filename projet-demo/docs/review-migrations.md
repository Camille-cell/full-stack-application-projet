# Review des migrations Alembic

## 1. Contexte

L'objectif de cet exercice était de renommer la colonne `tarif_jour` en `prix_jour` dans le modèle SQLAlchemy `Item`, puis de vérifier le comportement d'Alembic lors de la génération automatique d'une migration.

Deux objets ont été insérés dans la base avant la modification afin de vérifier que leurs données étaient conservées.

## 2. Migration générée

Après avoir renommé l'attribut tarif_jour de la classe Item en prix_jour dans le modèle backend/app/models/item.py, puis j'ai exécuté :

```bash
docker compose run --rm backend alembic revision --autogenerate -m "renommer tarif_jour en prix_jour"
```

**Observation :** autogenerate écrit alors dans la version de la migration 
```py
"op.add_column("items", sa.Column("prix_jour", sa.Numeric(8, 2)))
op.drop_column("items", "tarif_jour")"
```

L'autogénération d'Alembic compare le modèle SQLAlchemy avec le schéma de la base de données. Elle ne reconnaît pas nécessairement un renommage comme une opération de renommage : elle l'interpréte comme la suppression d'une colonne et l'ajout d'une autre.

## 3. Prédiction initiale

Si on appliquait cette migration, on perdrait les données insérées dans items.

## 4. Correction

J'ai corrigé la migration à la main en faisant un 'alter_column'

```python
op.alter_column(
    "items",
    "tarif_jour",
    new_column_name="prix_jour",
)
```

L'opération inverse est être prévue dans `downgrade()` pour restaurer le nom `tarif_jour`.


## 5. Vérification et conclusion

J'ai effectué un downgrade -1 :
```bash
 docker compose run --rm backend alembic downgrade -1
```
Puis j'ai vérifié les colonnes et les contraintes sur la table items :
```bash
                                       Table "public.items"
   Column    |           Type           | Collation | Nullable |              Default
-------------+--------------------------+-----------+----------+-----------------------------------
 id          | bigint                   |           | not null | nextval('items_id_seq'::regclass)
 owner_id    | bigint                   |           | not null |
 titre       | character varying(120)   |           | not null |
 description | text                     |           |          |
 tarif_jour  | numeric(8,2)             |           | not null |
 disponible  | boolean                  |           | not null |
 created_at  | timestamp with time zone |           | not null | now()
Indexes:
    "items_pkey" PRIMARY KEY, btree (id)
    "ix_items_owner_id" btree (owner_id)
Check constraints:
    "tarif_jour_positif" CHECK (tarif_jour > 0::numeric)
Foreign-key constraints:
    "items_owner_id_fkey" FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE
Referenced by:
    TABLE "reservations" CONSTRAINT "reservations_item_id_fkey" FOREIGN KEY (item_id) REFERENCES items(id) ON DELETE CASCADE
```
tarif jour à bien été renommé.
Les items n'ont pas été suprimés :
```bash
docker compose exec db psql -U postgres -d postgres -c "SELECT id, titre, tarif_jour FROM items;"
 id |     titre     | tarif_jour
----+---------------+------------
  5 | Vélo de test  |      15.00
  6 | Perceuse test |      20.00
```

**Conclusion :** l'autogénération Alembic est une aide à la création des migrations, mais le fichier généré doit être relu. Un renommage doit être traité explicitement pour éviter toute perte de données.