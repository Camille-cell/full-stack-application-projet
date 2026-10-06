# Review du schéma V2

| Point de contrôle | OK / KO | Ce que j'ai corrigé |
|---|---|---|
| Chaque table a une clé primaire | OK |  |
| Les clés étrangères sont déclarées avec `REFERENCES` | OK | Toutes les relations utilisent des clés étrangères nommées. |
| Les `ON DELETE` sont explicites et cohérents avec le métier | KO | `CASCADE` pour les objets dépendants (`items`, `reservations`, `avis`, `item_tags`). Aucun `ON DELETE` ajouté sur `borrower_id` car on ne veut pas supprimer le user si on supprime le borrower |
| La règle « un seul avis par réservation » est garantie par une contrainte `UNIQUE` | OK |  |
| La note est bornée par un `CHECK (note BETWEEN 1 AND 5)` | OK | |
| La table de liaison item/tag a une clé primaire composite | KO | ajout de la table de laison avec la `PRIMARY KEY (item_id, tag_id)` |
| Le libellé de tag est `UNIQUE` | OK | |
| Les contraintes sont nommées | OK | |
| Des index existent sur les clés étrangères | KO | Ajout d'index sur les FK. |
| Le non-chevauchement est réellement garanti | KO | Ajout d'une contrainte `EXCLUDE USING gist` pour les réservations actives. |
| Aucun type flottant pour un montant, aucun `TIMESTAMP` sans fuseau | OK | |

## Règle « réservation terminée avant avis »

La base garantit qu'un avis référence une réservation existante et qu'une réservation ne peut avoir qu'un seul avis.

En revanche, le schéma ne garantit pas directement que la réservation possède le statut `terminee` au moment de la création de l'avis. 

Supprimer un compte doit-il effacer l'historique des prêts que d'autres utilisateurs ont faits sur son matériel ? Et ses propres emprunts ? 

je ne veux pas effacer l'historique de ses prêts mais je veux effacer ses propres emprunts. 