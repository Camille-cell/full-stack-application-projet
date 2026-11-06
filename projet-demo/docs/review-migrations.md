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


## 5. Vérification 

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
# 6. Gestionnaire d'exeption

Pour éviter de répéter un try/except dans chaque route, on centralise la conversion des erreurs métiers en réponses HTTP dans app.main.py

# 7.Détection et correction du N+1 sur les items

La représentation d'un item inclut désormais son propriétaire
via un schéma de lecture limité à `id` et `display_name`.

- Avant correction : 22 requêtes SELECT pour GET /items?limit=50.
- Après correction : 2 requêtes SELECT pour GET /items?limit=50.

Cause : l'accès à `item.owner` pendant la sérialisation Pydantic
déclenchait le chargement paresseux de la relation SQLAlchemy.

Correction : ajout de `selectinload(Item.owner)` dans
`ItemRepository.list()`.

# 8. Modification du frontend

Le backend exige désormais un champ owner_id lors de la création d'un item. L'ancien frontend, qui n'envoyait pas ce champ, reçoit donc une réponse HTTP 422 Unprocessable Entity.
C'est pourquoi il faut ajouter owner_id dans la requête de création. 
Les fichiers modifiés sont : 
- frontend/app/routers/items.py, dans la route create_item_page, ajout de owner_id=1 lors de l'appel à api_client.create_item().
- frontend/app/api_client.py, ajout du paramètre owner_id à la méthode create_item() et transmission de cette valeur dans le payload JSON envoyé au backend.
Changement de contrat : le backend attend désormais que chaque item possède un propriétaire. Le frontend doit donc transmettre l'identifiant d'un utilisateur existant dans la base de données.

# 8. conclusion
**Conclusion :** l'autogénération Alembic est une aide à la création des migrations, mais le fichier généré doit être relu. Un renommage doit être traité explicitement pour éviter toute perte de données.