# AGENTS.md — GearShare

## Projet et stack
- GearShare : application de prêt de matériel entre étudiants.
- Backend : Python 3.12, FastAPI, Pydantic, SQLAlchemy 2, Alembic.
- Données : PostgreSQL ; exécution avec Docker et Docker Compose.
- Frontend : application Python séparée ; elle communique avec le backend uniquement par l’API REST.
- Tests : pytest. Respecter l’architecture en couches et les contrats HTTP.

## Arborescence
- `backend/app/routers/` : endpoints HTTP, dépendances et traduction des entrées/sorties.
- `backend/app/services/` : règles métier, validations métier et contrôles d’autorisation.
- `backend/app/repositories/` : requêtes SQLAlchemy et accès à la base.
- `backend/app/models/` : modèles et contraintes SQLAlchemy.
- `backend/app/schemas/` : schémas Pydantic d’entrée et de sortie.
- `backend/app/core/` et `backend/app/api/` : configuration, sécurité, exceptions et dépendances API.
- `backend/alembic/versions/` : migrations versionnées.
- `backend/tests/` : tests pytest de l’API et des règles métier.
- `frontend/app/` : routes, vues/templates et client HTTP du frontend.

## Commandes (depuis la racine du dépôt)
- Démarrer/reconstruire : `docker compose up --build`
- Démarrer en arrière-plan : `docker compose up --build -d`
- Arrêter : `docker compose down`
- Tests backend (conteneur démarré) : `docker compose exec backend pytest -q`
- Créer une migration : `docker compose exec backend alembic revision --autogenerate -m "description"`
- Appliquer les migrations : `docker compose run --rm migrate`
- Vérifier la révision : `docker compose exec backend alembic current`
- Si le service `backend` n’est pas démarré, le lancer avant `exec`. Vérifier et relire toute migration générée avant application.

## Conventions d’architecture et de code
- Garder les routers minces : HTTP, dépendances, schémas, appels aux services et réponses uniquement.
- Placer les règles métier dans `services/`, jamais dans les routers.
- Réserver `repositories/` aux opérations de persistance ; ne pas y placer de logique métier.
- Déclarer les validations de format et de contrat dans les schémas Pydantic ; elles doivent apparaître dans OpenAPI.
- Déclarer aussi les invariants durables dans PostgreSQL : `UNIQUE`, `CHECK`, clés étrangères, `ON DELETE` et index nécessaires.
- Utiliser les exceptions métier ; le handler global les traduit en HTTP : ressource absente `404`, conflit/règle d’unicité `409`, accès interdit `403`. Authentification invalide ou absente : `401` avec `WWW-Authenticate: Bearer`. Entrée invalide : `422` via Pydantic/FastAPI.
- Retourner `201` pour une création réussie ; utiliser les codes de succès cohérents avec l’opération.
- Protéger les routes d’écriture avec `CurrentUser`. Le service vérifie l’ownership et lève `AccesRefuse` si nécessaire.
- Nommer les tests d’acceptation `test_ac_<story>_<critère>_...` ; couvrir les cas nominaux, erreurs, permissions et limites. Un test doit échouer si la règle testée est supprimée ou cassée.
- Garder les schémas de lecture exempts de champs sensibles, notamment `password_hash`.

## Interdits
- Aucun secret, mot de passe, token ou clé privée dans le code, les logs, les exemples commités ou le dépôt ; utiliser les variables d’environnement (`.env` non versionné).
- Ne jamais modifier une migration déjà appliquée : créer une nouvelle migration corrective.
- Ne jamais lire `owner_id`, `borrower_id` ou toute identité/autorisation depuis le corps d’une requête ; dériver l’identité de `CurrentUser`/JWT côté backend.
- Ne pas contourner les services ou repositories depuis un router, ni placer des requêtes SQL ou des règles métier dans le frontend.
- Ne pas accepter une migration générée sans examiner son `upgrade()` et son `downgrade()` ; éviter toute perte de données non explicitement prévue.
