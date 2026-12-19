# Chronologie du développement — Avis et réputation des prêteurs

## Méthode et limites

Cette chronologie combine les horodatages des sessions locales Copilot et les commits visibles dans l’historique Git. Elle ne déduit pas d’un commit quel prompt l’a produit. Les prompts sont documentés dans le dossier [prompts](prompts/README.md).

- Les dates de sessions ci-dessous sont en UTC, telles que retournées par l’historique local.
- Les heures Git conservent le fuseau enregistré dans les métadonnées du commit (`+01:00`).
- Les fichiers listés pour les commits proviennent de `git show --name-status`.
- Aucun historique de base de données ou journal de CI n’a été utilisé pour certifier les résultats de tests.

## Conversations Copilot accessibles

| Date (UTC) | Session locale | Étape observée |
|---|---|---|
| 2026-12-18 17:39–20:38 | `e922d5a1-a279-4635-9544-0f2366080508`, « Cadrage fonctionnalité pour GearShare » | Découverte du besoin, clarifications, rédaction de la fiche, retours sur le statut et décisions de contenu. Les prompts exacts sont dans [01-specification.md](prompts/01-specification.md). |
| 2026-12-18 21:01–21:46 | `5c4a8c9a-7ba4-4965-a448-c38da7ce4faa`, « Plan technique pour avis sur prêteurs » | Plan initial et deux séries de corrections humaines. Voir [02-planification.md](prompts/02-planification.md). |
| 2026-12-19 08:00–10:56 | `7920b638-0ef6-4ce9-9196-71285e37663e`, « implémentation étape une plan.md » | Implémentation par étapes, revue finale, analyse migrations et corrections ciblées. Voir [03-implementation.md](prompts/03-implementation.md) et [04-revue-et-corrections.md](prompts/04-revue-et-corrections.md). |

Les sessions disponibles identifient les conversations, pas toujours le sous-agent ayant répondu. Le dépôt contient des profils [planificateur](../../../.github/agents/planificateur.agent.md) et [relecteur](../../../.github/agents/relecteur.md); aucun profil développeur ou transcript distinct de délégation développeur n’a été retrouvé.

## Commits Git vérifiés

| Date Git | Commit | Sujet | Fichiers / étape attestés par Git |
|---|---|---|---|
| 2026-12-18 21:51:09+01:00 | `1ddf88ebe40174899a5f9f026ba76592798c7e68` | `tp6 étape 0 à 3` | Ajoute les profils `planificateur.agent.md` et `relecteur.md`, `AGENTS.md`, les templates de fiche et de plan, ainsi que la première fiche `docs/features/avis-preteurs/avis-preteurs.md`. |
| 2026-12-18 22:55:36+01:00 | `d1a997fd17a14282dfb25a0e18222ea73d2aaf59` | `tp 6 étape 4` | Modifie la fiche existante et ajoute `docs/features/avis-preteurs/plan.md`. Le sujet du commit ne décrit pas précisément la liste de fichiers. |
| 2026-12-19 09:22:21+01:00 | `2535b68386b8e1fcb1e0e63ebe329c044a89c7bd` | `tp6 implementation du plan étape 1` | Ajoute la migration `9bf83c1e12ad_add_reservation_terminee_at.py`, les modèles/services/routes/tests de réservation, et contient aussi la création initiale du modèle `Avis`, de `a6c841f3092d_create_avis.py` et des tests de migration. Le contenu du commit dépasse donc son intitulé « étape 1 ». |
| 2026-12-19 10:17:37+01:00 | `a16c5eb4674be97c5c3ff887baded1db93d98d76` | `TP6 implementation du plan de l'étape 2` | Modifie `a6c841f3092d_create_avis.py`, le modèle `Avis`, les tests de migration et `docker-compose.yml`; la version de ce commit rend `preteur_id` historique sans FK et introduit un snapshot de prêteur. |
| 2026-12-19 10:38:08+01:00 | `59e04a89835424785b6582b93ca91230565692cd` | `TP6 implementation du plan de l'étape 3` | Ajoute repository, service, schémas et route API pour les avis; adapte exceptions et application; ajoute `backend/tests/test_avis.py`. |
| 2026-12-19 11:23:39+01:00 | `54d1bf5d813995670dd7976cf645483343f82b71` | `TP6 implémentation de l'étape 4 du plan` | Ajoute `58305ee86528_add_preteur_display_name_snapshot.py` et modifie les routes/services objets ainsi que le client API, routes et template frontend. À ce point de l’historique, `a6` contenait aussi le snapshot, ce qui créait le doublon signalé ensuite. |
| 2026-12-19 12:04:07+01:00 | `dba4d45e6d5c20b6ebd4eeff14fdc6f732d86893` | `modfications suite à la revue (étape 6)` | Retire le snapshot prêteur de la migration de création `a6`, laissant la migration `583` comme propriétaire de cette colonne; ajoute `avis_depose` à la réponse réservée aux emprunteurs et son calcul backend; corrige AC-03.1 pour trois notes 4, 5, 4 et ajoute le test d’état persistant. Le commit modifie aussi les routes/services/schémas et le template frontend. |
| 2026-12-19 12:15:47+01:00 | `ad03338dfa72e9490f8d44eb26972d2fff8b50a7` | `feat: add lender reviews and reputation` | Ajoute la fiche sous `docs/features/avis/` et renomme l’ancien plan en `docs/features/avis/plan.md`. Cela atteste un déplacement documentaire, pas un prompt. |

### Fichiers exacts par commit

Chemins relatifs au dossier du projet (`projet-demo/` dans la sortie Git), avec les statuts Git : `A` ajouté, `M` modifié, `R100` renommage identique.

- `1ddf88e` — `A .github/agents/planificateur.agent.md`; `A .github/agents/relecteur.md`; `A .vscode/settings.json`; `A AGENTS.md`; `A docs/features/avis-preteurs/avis-preteurs.md`; `A docs/features/template/fiche-feature.md`; `A docs/features/template/plan-implementation.md`.
- `d1a997f` — `M docs/features/avis-preteurs/avis-preteurs.md`; `A docs/features/avis-preteurs/plan.md`.
- `2535b68` — `M backend/alembic/env.py`; `A backend/alembic/versions/9bf83c1e12ad_add_reservation_terminee_at.py`; `A backend/alembic/versions/a6c841f3092d_create_avis.py`; `M backend/app/models/__init__.py`; `A backend/app/models/avis.py`; `M backend/app/models/reservation.py`; `M backend/app/repositories/reservation.py`; `M backend/app/routers/items.py`; `M backend/app/routers/reservations.py`; `M backend/app/schemas/reservation.py`; `M backend/app/services/item.py`; `M backend/app/services/reservation.py`; `M backend/tests/conftest.py`; `A backend/tests/test_avis_migration.py`; `M backend/tests/test_reservation.py`; `M docs/features/avis-preteurs/avis-preteurs.md`.
- `a16c5eb` — `M backend/alembic/versions/a6c841f3092d_create_avis.py`; `M backend/app/models/avis.py`; `M backend/tests/test_avis_migration.py`; `M docker-compose.yml`.
- `59e04a8` — `M backend/app/core/exceptions.py`; `M backend/app/main.py`; `A backend/app/repositories/avis.py`; `A backend/app/routers/avis.py`; `A backend/app/schemas/avis.py`; `A backend/app/services/avis.py`; `A backend/tests/test_avis.py`.
- `54d1bf5` — `A backend/alembic/versions/58305ee86528_add_preteur_display_name_snapshot.py`; `M backend/app/routers/items.py`; `M backend/app/services/item.py`; `M frontend/app/api_client.py`; `M frontend/app/main.py`; `M frontend/app/routers/items.py`; `M frontend/app/routers/reservations.py`; `M frontend/app/templates/items/detail.html`.
- `dba4d45` — `M backend/alembic/versions/a6c841f3092d_create_avis.py`; `M backend/app/repositories/avis.py`; `M backend/app/routers/reservations.py`; `M backend/app/schemas/reservation.py`; `M backend/app/services/reservation.py`; `M backend/tests/test_avis.py`; `M frontend/app/routers/reservations.py`; `M frontend/app/templates/items/detail.html`.
- `ad03338` — `A docs/features/avis/avis.md`; `R100 docs/features/avis-preteurs/plan.md → docs/features/avis/plan.md`.

## Corrections après revue : distinction avec les faits Git

La revue Copilot a identifié le doublon de colonne, des écarts de tests et le formulaire affiché après une nouvelle visite. La réponse d’investigation suivante était explicitement en lecture seule. La demande corrective qui l’a suivie correspond aux changements du commit `dba4d45`.

Un autre rapport présent dans le dépôt, [retour-experience-agents.md](comptes-rendus/retour-experience-agents.md), affirme qu’une migration `9e53fc550202_fix_avis_historical_lender_reference.py` a été appliquée et que 87 tests backend ont réussi. Au début de cette collecte, Git signalait ce fichier de migration comme non suivi; le rapport est lui-même un document de travail non commité. En parallèle, la demande corrective Copilot mentionne 86 tests backend et les réponses Copilot indiquent que les tests n’ont pas pu être exécutés dans son environnement. Ces éléments sont des affirmations de sources différentes; ils ne permettent pas d’établir ici quelle base a été modifiée ni de certifier un résultat de test.

Les autres changements non commis visibles au début de la collecte ne sont pas des commits et ne sont pas attribués à une étape Copilot sans preuve supplémentaire. Cette chronologie n’invente pas de prompt à partir des messages de commit.

