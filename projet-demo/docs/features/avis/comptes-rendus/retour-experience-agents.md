# Retour d'expérience — Utilisation des agents Copilot

**Projet :** GearShare  
**Fonctionnalité :** Avis et réputation des prêteurs  
**Période :** 18–19 décembre 2026

## 1. Objectif

Cette fonctionnalité a été développée avec l'aide d'agents Copilot spécialisés dans la spécification, la planification, l'implémentation et la revue de code.

L'objectif était de déléguer certaines tâches tout en conservant la maîtrise des décisions fonctionnelles et techniques.

Le travail a notamment porté sur :
- la clôture explicite d'une réservation ;
- la création d'un avis par l'emprunteur ;
- la note de 1 à 5 et le commentaire facultatif ;
- la consultation des avis et de la réputation du prêteur ;
- la conservation des avis après suppression des comptes associés.

## 2. Erreurs et problèmes rencontrés

### 2.1. Mauvaise conception initiale de la relation avec le prêteur

**Fichiers concernés :**
- `backend/alembic/versions/a6c841f3092d_create_avis.py`
- `backend/app/models/avis.py`

La première version de la migration `a6c841f3092d`, présente dans le commit `2535b68`, définissait :
- `preteur_id` comme nullable ;
- une clé étrangère vers `users.id` ;
- une suppression avec `ON DELETE SET NULL`.

Cette conception ne respectait pas complètement le besoin fonctionnel : conserver l'identité historique du prêteur dans un avis même après la suppression de son compte.

La conception a ensuite été corrigée dans le commit `a16c5eb` :
- `preteur_id` est devenu obligatoire ;
- la clé étrangère vers `users` a été supprimée ;
- un snapshot du nom du prêteur a été ajouté.

L'identifiant du prêteur est ainsi conservé comme référence historique, sans dépendre de l'existence actuelle de son compte.

**Conséquence :** la migration ayant déjà été exécutée dans la base de développement, la modification de son fichier n'a pas modifié le schéma de cette base. Alembic considérait toujours la migration comme appliquée.

**Détection :** comparaison des versions historiques avec `git show`, inspection de la table avec PostgreSQL et comparaison avec le modèle SQLAlchemy.

**Correction :** création d'une nouvelle migration `9e53fc550202_fix_avis_historical_lender_reference.py`, qui :
- supprime `fk_avis_preteur_id` ;
- impose `NOT NULL` sur `preteur_id`.

La correction a été appliquée sans perte des deux avis présents dans la base.

**Enseignement :** une migration déjà appliquée ne doit pas être réécrite pour corriger le schéma d'une base existante. Il faut créer une nouvelle migration corrective.

### 2.2. Tests de migration initialement insuffisamment robustes

**Fichier concerné :**
- `backend/tests/test_avis_migration.py`

Pendant le développement, deux difficultés ont été rencontrées.

La première concernait la vérification de la contrainte sur la note. PostgreSQL peut représenter `BETWEEN 1 AND 5` sous la forme `note >= 1 AND note <= 5`. Une assertion trop stricte sur la représentation SQL risquait donc de signaler une erreur alors que la contrainte était correcte.

La seconde concernait un test de suppression d'entités liées : la suppression du prêteur échouait à cause d'une référence de réservation incohérente dans les données de test.

Ces difficultés ont nécessité de distinguer les défauts de la migration des défauts de vérification et de préparation des données de test.

**Enseignement :** les tests doivent vérifier le comportement et les contraintes réellement attendus, sans dépendre inutilement de la représentation textuelle interne de PostgreSQL. Les données de test doivent également respecter les relations entre les entités.

### 2.3. Migration corrective générée avec un downgrade incomplet

Lors de la création de la migration corrective, le fichier initial contenait un `downgrade()` vide (`pass`).

Ce comportement ne permettait pas de revenir proprement à l'état précédent du schéma.

Le downgrade a été complété pour :
- rendre `preteur_id` nullable ;
- recréer l'ancienne clé étrangère vers `users.id`, avec `ON DELETE SET NULL`.

Cette opération peut toutefois échouer si des avis référencent des prêteurs qui n'existent plus. Ce comportement est préférable à une suppression ou une altération silencieuse des données historiques.

**Enseignement :** le code généré par un agent doit être vérifié dans les deux sens. Une migration ne doit pas être considérée comme terminée uniquement parce que son `upgrade()` fonctionne.

## 3. Limites du processus agentique

L'expérience a mis en évidence plusieurs limites :

- Un agent peut produire une migration techniquement valide mais incompatible avec une règle métier importante.
- Une modification d'un fichier de migration ne met pas automatiquement à jour une base dans laquelle cette migration a déjà été exécutée.
- Des tests peuvent réussir sur une base isolée alors que la base de développement présente un schéma différent.
- La génération d'un fichier de migration ne garantit pas que son `downgrade()` soit correctement implémenté.
- L'affectation de Copilot à une pull request ne constitue pas, à elle seule, une revue effective du code.

Les agents ont donc été utilisés comme des assistants de développement et non comme des validateurs autonomes.

## 4. Vérifications humaines effectuées

Plusieurs vérifications ont été réalisées manuellement :

1. Lecture de la spécification et du plan avant et pendant l'implémentation.
2. Inspection des modèles SQLAlchemy et des migrations Alembic.
3. Consultation de l'historique Git pour comparer les versions successives d'une migration.
4. Inspection des contraintes et colonnes réellement présentes dans PostgreSQL.
5. Vérification de la conservation des avis après suppression des entités liées.
6. Exécution des tests dédiés aux migrations.
7. Exécution de l'ensemble des tests backend après correction.

Cette démarche a permis de détecter un écart que la seule lecture du code et le statut Alembic ne permettaient pas de voir.

## 5. Bilan de validation

À la date du 19 décembre 2026 :

| Vérification | Résultat |
|---|---|
| Migration corrective appliquée | Réussie |
| Révision Alembic | `9e53fc550202 (head)` |
| `preteur_id` non nullable | Confirmé |
| Absence de FK sur `preteur_id` | Confirmée |
| FK réservation et emprunteur | Conservées |
| Nombre d'avis conservés | 2 |
| Tests de migration | 10 réussis |
| Tests backend complets | 87 réussis |
| Warnings | 2 avertissements de dépendances |

La suite backend a été exécutée avec :

```bash
docker compose run --rm --no-deps --entrypoint sh backend -c 'pytest -q'
```

Résultat :

```text
87 passed, 2 warnings in 22.89s
```

Les deux avertissements concernent des dépréciations dans Starlette et AnyIO, et non des échecs de tests.

## 6. Conclusion personnelle

L'utilisation des agents Copilot a permis d'accélérer la réalisation de la fonctionnalité et de structurer le travail en plusieurs étapes.

Cependant, cette expérience montre que la qualité du résultat dépend fortement de la précision de la spécification, de la qualité des consignes et de la vérification humaine.

L'erreur la plus importante a concerné la migration de la table `avis` : la conception initiale ne respectait pas le besoin de conservation historique du prêteur et sa correction tardive a provoqué une divergence entre le schéma de la base et les migrations actuelles.

La comparaison de l'historique Git, l'inspection PostgreSQL et la création d'une migration corrective ont permis de résoudre le problème.

**Bilan :** les agents sont utiles pour produire du code et accélérer les tâches, mais ils ne remplacent ni la compréhension de l'architecture, ni la validation des règles métier, ni les tests sur une base réellement représentative.
