# Chronologie du développement — Rappels de réservation

## Méthode et limites

Cette chronologie combine les horodatages des conversations locales Copilot et les commits visibles
dans Git. Elle ne déduit pas d’un commit quel prompt l’a produit. Les prompts retrouvés sont
retranscrits dans le dossier [prompts](prompts/README.md).

- Les horodatages de sessions sont en UTC, comme renvoyés par l’historique local.
- Les heures Git conservent le fuseau enregistré dans les métadonnées des commits.
- Les conversations disponibles ne certifient pas de façon uniforme les tests exécutés ; les
  résultats et limites rapportés sont décrits dans le [compte rendu de revue](comptes-rendus/revue-technique.md).
- Cette chronologie ne constitue pas un journal exhaustif de tous les environnements Copilot.

## Conversations Copilot accessibles

| Date (UTC) | Session locale | Étape observée |
|---|---|---|
| 2026-12-20 09:44–10:49 | `e90fc18e-db48-4749-9623-811fb96e8aee`, « Je souhaite développer une nouvelle fonctionnalité pour mon application GearShare » | Cadrage, clarifications des règles de rappel et définition du MVP. Voir [01 — Spécification](prompts/01-specification.md). |
| 2026-12-20 11:08–11:14 | `98c24fae-8326-4bdb-868b-0eaca504a742`, « Je souhaite maintenant passer à l'étape de planification… » | Demande de plan et révision des règles de date, des scénarios de rappel et de la couverture de tests. Voir [02 — Planification](prompts/02-planification.md). |
| 2026-12-20 11:31–13:18 | `79cc7004-572e-4db6-92dc-c07757b21675`, « Tu peux maintenant passer à l'implémentation… » | Étapes 1 à 4, puis corrections de tests backend et frontend. Voir [03 — Implémentation](prompts/03-implementation.md). |
| 2026-12-20 14:23–14:50 | `f302c40b-b016-44f2-b3a0-a6a70f70f377`, « Revue de code — Fonctionnalité Rappels de réservation » | Revue initiale et deux relectures après modifications. |
| 2026-12-20 14:31–14:49 | `98e7f0a7-a15d-42aa-b9f4-5c0555e25751`, « À la suite de la revue de code… » | Corrections de concurrence et CSRF, compléments de tests et correction d’affichage. Voir [04 — Revue et corrections](prompts/04-revue-et-corrections.md). |

Les métadonnées de conversation n’identifient pas toujours l’agent ayant produit la réponse. Les
fichiers d’agents du dépôt ne prouvent pas à eux seuls leur invocation. Aucun transcript séparé de
délégation à un agent développeur n’a été retrouvé.

## Commits Git vérifiés

| Date Git | Commit | Sujet | Faits attestés |
|---|---|---|---|
| 2026-12-20 12:05:36+01:00 | `10bd0da` | `ajout de la fiche feature rappel-reservation` | Ajoute la documentation de fiche de la fonctionnalité. |
| 2026-12-20 16:00:18+01:00 | `edf2c0f` | `implémentation de l'étape 2 à 4 du plan` | Commit d’implémentation dont le sujet annonce les étapes 2 à 4. Il ne prouve pas, à lui seul, quel prompt a provoqué chaque changement ni les résultats des tests. |

Ces identifiants courts et sujets proviennent de `git log` sur la branche consultée. Aucun autre
commit de cette branche n’a été utilisé ici pour attribuer les prompts. La présente documentation
est ajoutée après ces commits et n’est pas incluse dans ceux-ci.

## Séparation des sources

La fiche et le plan sont les références fonctionnelle et technique de la fonctionnalité. Les
conversations servent à tracer les demandes et clarifications ; Git établit les fichiers et commits
enregistrés. Les résultats de revue et les limites des validations rapportées sont détaillés dans le
[compte rendu technique](comptes-rendus/revue-technique.md).
