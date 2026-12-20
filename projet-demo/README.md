# GearShare

**GearShare** est une application web de partage et de réservation d'objets entre utilisateurs. Elle permet de publier des objets, de consulter les annonces, de réserver des objets proposés par d'autres membres et de gérer ses propres prêts et emprunts.

Ce projet a été développé dans le cadre d'un travail de développement full-stack, avec une attention particulière portée à la structuration du code, à la sécurité des échanges et à la qualité des tests.

## 1. Présentation du projet

L'objectif de GearShare est de faciliter le prêt et le partage d'objets entre particuliers.

Chaque utilisateur peut :
- Créer un compte et se connecter.
- Publier des objets et gérer leur disponibilité.
- Consulter et rechercher les annonces.
- Réserver des objets proposés par d'autres utilisateurs.
- Suivre ses réservations et gérer les prêts qu'il propose.
- Consulter les informations liées à ses activités.

L'application repose sur une architecture séparant le frontend, le backend et la base de données.

## 2. Lancer le projet

### Démarrage rapide

```bash
git clone <url-du-depot>
cd <dossier-du-depot>/projet-demo
cp .env.example .env
docker compose up
```

Le fichier `.env.example` fonctionne tel quel (base de données, clé JWT de démonstration). Au premier démarrage, le service `migrate` applique toutes les migrations Alembic puis crée des données de démonstration (script `backend/app/seed.py`, désactivable avec `SEED_DEMO_DATA=false`).

Une fois les conteneurs démarrés, ouvre http://localhost:8080 et connecte-toi avec l'un de ces comptes (même mot de passe pour tous : `GearShare-Demo-2026`) :

| Email | Nom |
|---|---|
| alice@gearshare.dev | Alice |
| bob@gearshare.dev | Bob |
| camille@gearshare.dev | Camille |

L'API est disponible sur http://localhost:8000 (documentation interactive sur `/docs`). La clé JWT de `.env.example` est réservée au développement local : pour un vrai déploiement, génère-en une avec `openssl rand -hex 32`.


Le projet utilise Docker Compose pour démarrer les différents services.

Le service `migrate` attend que PostgreSQL soit prêt, puis exécute `alembic upgrade head`. Le backend ne démarre qu'après la réussite des migrations. La migration `9e53fc550202` supprime la clé étrangère historique sur `avis.preteur_id` uniquement si elle existe : les bases récentes ne la créent plus, mais certaines bases plus anciennes peuvent encore la contenir.

Attention : le `downgrade()` de cette migration recrée cette clé étrangère et rend `preteur_id` nullable. Ce retour ne correspond donc pas exactement au schéma d'une base neuve créée avec la migration précédente, qui n'a pas cette clé étrangère et garde la colonne non nullable. Vérifier les données et le schéma avant d'utiliser ce downgrade.

Depuis le répertoire racine du projet :

```bash
docker compose up --build -d
```

Pour consulter les logs :

```bash
docker compose logs -f
```

Pour exécuter les tests backend :

```bash
docker compose exec backend pytest -q
```

Pour exécuter les tests frontend :

```bash
cd frontend
python -m pytest -q
```

La configuration des variables d'environnement est nécessaire avant le démarrage. Les secrets et mots de passe ne doivent pas être versionnés dans Git.
## 3. Technologies utilisées

| Partie | Technologies |
|---|---|
| Backend | Python, FastAPI |
| Frontend | FastAPI, Jinja2, HTML, CSS |
| Base de données | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Authentification | JWT |
| Conteneurisation | Docker, Docker Compose |
| Tests | Pytest |
| Gestion de versions | Git, GitHub |
| Assistance au développement | GitHub Copilot (agents) |

## 4. Architecture et méthode de développement

Le projet suit une architecture organisée en plusieurs couches afin de séparer les responsabilités.

### Backend

Le backend est structuré autour de quatre couches principales :

- **Routers** : réception des requêtes HTTP, validation des paramètres et transmission aux services.
- **Services** : orchestration des opérations et application des règles métier.
- **Repositories** : accès aux données et exécution des requêtes SQLAlchemy.
- **Models et Schemas** : représentation des données en base et validation des échanges avec l'API.

Cette organisation permet de limiter les responsabilités de chaque composant et de faciliter les tests.

### Frontend

Le frontend utilise FastAPI et Jinja2 pour générer les pages HTML. Il communique avec le backend à travers un client API dédié.

Les templates sont séparés de la logique des routes et les styles sont centralisés dans les fichiers CSS.

### Organisation du développement

Le développement a été réalisé progressivement, fonctionnalité par fonctionnalité :

1. Analyse du besoin et rédaction des critères d'acceptation.
2. Définition des règles métier et des cas particuliers.
3. Découpage de l'implémentation entre backend et frontend.
4. Développement sur des branches Git dédiées.
5. Écriture et exécution des tests.
6. Relecture indépendante du code.
7. Corrections avant création de la pull request et fusion.

GitHub Copilot a été utilisé comme assistant de développement, notamment avec des agents spécialisés dans l'implémentation et la relecture.

Les modifications générées ont été examinées et testées avant validation.

## 5. Fonctionnalités développées

### Gestion des utilisateurs et authentification
- Création de comptes et connexion.
- Authentification par JWT.
- Identification de l'utilisateur à partir de son jeton.
- Protection des opérations nécessitant une authentification.

### Gestion des objets
- Publication et consultation d'objets.
- Gestion de la disponibilité.
- Association de chaque objet à son propriétaire.
- Consultation des objets d'un utilisateur.

### Recherche d'annonces
- Recherche et filtrage des objets publiés.
- Consultation des annonces correspondant aux critères de recherche.
- Accès aux fiches détaillées des objets.

### Réservations
- Création et suivi des réservations.
- Gestion des différents statuts : active, terminée et annulée.
- Contrôle des chevauchements de réservations.
- Protection des opérations de clôture et d'annulation.

### Rappels de réservation
Le tableau de bord permet de suivre les échéances importantes :
- Réservations qui commencent prochainement.
- Réservations qui commencent le jour même.
- Réservations en cours et échéances proches.
- Réservations arrivées à expiration et restant à clôturer.

La clôture d'une réservation échue est réservée à son propriétaire.

### Statistiques personnelles

Le tableau de bord présente cinq indicateurs cumulés :
- Nombre d'emprunts actifs.
- Nombre d'emprunts terminés.
- Nombre de prêts actifs.
- Nombre de prêts terminés.
- Nombre total d'objets possédés.

Il affiche également les cinq objets les plus récemment publiés par l'utilisateur.

Une page « Mes objets » permet de consulter l'ensemble de ses objets avec pagination et indication de disponibilité.

## 6. Tests et qualité

Les tests sont répartis entre le backend et le frontend.

### Backend
Les tests vérifient notamment :
- Le comportement des endpoints.
- Les règles métier des réservations.
- Les permissions et l'authentification.
- L'isolation des données entre utilisateurs.
- Les agrégations statistiques.
- La pagination des objets personnels.

Les tests utilisent une base PostgreSQL dédiée, `gearshare_test`, distincte de la base de développement.

### Frontend
Les tests vérifient notamment :
- Le rendu des pages.
- Les redirections des utilisateurs non connectés.
- Les appels au client API.
- Les messages d'erreur.
- La pagination et l'affichage des objets.
- Le comportement des rappels et du tableau de bord.

## 7. Retour d'expérience : utilisation de GitHub Copilot

L'utilisation de GitHub Copilot et de ses agents a permis d'accélérer certaines tâches, notamment la génération de code, la rédaction de tests et l'analyse de fichiers.

Cependant, plusieurs situations ont montré que le code proposé par un agent ne pouvait pas être considéré comme correct sans vérification.

### 7.1. Une mauvaise gestion de la propriété des objets

Lors d'une étape de développement, certains objets ont été associés au mauvais utilisateur : des objets appartenant à Alice avaient un `owner_id` correspondant à un autre compte.

Le problème a été identifié en confrontant les données en base avec les identifiants réels des utilisateurs.

La correction a consisté à ne plus faire confiance à un identifiant propriétaire transmis par le frontend. Le backend doit déterminer le propriétaire à partir de l'utilisateur authentifié par JWT.

Cette situation a conduit à renforcer les tests d'isolation entre utilisateurs, notamment avec des comptes distincts Alice et Bob.

### 7.2. Des tests qui ne correspondaient plus à l'architecture

Lors de l'évolution vers SQLAlchemy et PostgreSQL, les tests utilisaient encore d'anciennes fixtures reposant sur une base simulée en mémoire (`FAKE_DB`).

Cette incohérence a été repérée en comparant la configuration réelle de l'application avec celle de `tests/conftest.py`.

Il a fallu faire évoluer l'environnement de test pour utiliser une base PostgreSQL dédiée, avec des sessions SQLAlchemy et des utilisateurs authentifiés distincts.

Cela a permis de tester les véritables contraintes de la base et les permissions dans des conditions plus proches de l'utilisation réelle.

### 7.3. Des tests générés avec des données incohérentes

Lors de l'ajout des tests statistiques, un test créait une réservation avec une date de début en 2028 tout en conservant une date de fin par défaut en 2027.

La base rejetait cette insertion à cause de la contrainte `dates_coherentes`.

L'erreur a été identifiée en examinant les données fournies au helper de test et la contrainte SQL correspondante.

La correction a été apportée au test, sans affaiblir la contrainte de la base de données.

### 7.4. Une erreur Python liée au nom d'une méthode

L'ajout d'une méthode `list_for_owner()` dans `ItemService` a provoqué une erreur au chargement des tests :

`TypeError: 'function' object is not subscriptable`

L'analyse du code a montré que le nom `list` utilisé pour une méthode de la classe pouvait masquer le type intégré Python dans l'évaluation de l'annotation `list[Item]`.

La correction a consisté à différer l'évaluation des annotations avec `from __future__ import annotations`, sans changer le comportement de la méthode.

### 7.5. Une annotation de retour incompatible avec FastAPI

Sur le frontend, l'ajout d'une route retournant `HTMLResponse | RedirectResponse` a empêché FastAPI de charger l'application.

L'erreur est apparue dès l'import du `conftest.py`, avant même l'exécution des tests.

FastAPI essayait de construire un modèle de réponse Pydantic à partir de cette union de classes de réponse.

La correction proposée consiste à déclarer `response_model=None` sur le décorateur de la route, tout en conservant l'annotation de retour Python.

### 7.6. Une relecture nécessaire après génération du code

Les agents ont également produit des modifications qui méritaient d'être simplifiées ou corrigées :
- Plusieurs méthodes alias redondantes dans les repositories.
- Des tests qui ne couvraient pas tous les statuts de réservation.
- Une couverture incomplète des erreurs API dans les tests frontend.
- Des fins de ligne Windows introduites dans certains fichiers, générant du bruit dans les diffs.
- Une modification accidentelle du texte de la fiche fonctionnelle.

La revue indépendante a permis de détecter ces problèmes et de demander des corrections ciblées.

### 7.7. Ce que j'en retiens

Copilot est un outil utile pour accélérer le développement, mais il ne remplace ni la compréhension du projet ni la validation technique.

Un agent peut produire du code syntaxiquement correct mais incohérent avec l'architecture existante, oublier un cas métier ou écrire un test qui ne respecte pas les contraintes de la base.

La méthode la plus efficace a été de :
- Fournir aux agents un contexte précis et des critères d'acceptation explicites tout en me laissant guider pour spécifier mes besoins.
- Découper les demandes en tâches limitées et procéder tâche par tâche.
- Examiner les modifications avec Git avant de les accepter.
- Exécuter les tests backend et frontend.
- Utiliser un agent relecteur distinct pour identifier les défauts et corriger les erreurs liées aux tests.
- Vérifier les corrections plutôt que de considérer le rapport de l'agent comme une preuve.

**Le principal enseignement est que l'IA peut accélérer la production de code, mais que la responsabilité de sa cohérence, de sa sécurité et de sa qualité reste celle du développeur.**



## 8. Conclusion

GearShare est un projet permettant de mettre en pratique le développement d'une application full-stack avec une API structurée, une base relationnelle, une authentification et des tests automatisés.

Au-delà des fonctionnalités développées, ce projet a été l'occasion de travailler sur la conception d'une architecture maintenable, la gestion des données et des permissions, la qualité logicielle et l'utilisation raisonnée d'outils d'IA dans un processus de développement.