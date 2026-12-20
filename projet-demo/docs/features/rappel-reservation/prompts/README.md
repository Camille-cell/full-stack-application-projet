# Dossier des prompts — Rappels de réservation

## Périmètre et méthode

Ce dossier rassemble les messages utilisateur retrouvés dans l’historique local Copilot
disponible et les distingue des faits établis par Git. Les prompts sont des sources de demande ;
ils ne prouvent pas à eux seuls que chaque changement a été réalisé ou validé.

Sources consultées :

- les sessions locales de cadrage, planification, implémentation, revue et corrections listées dans
  la [chronologie de développement](../chronologie-developpement.md) ;
- la [fiche](../fiche.md), le [plan](../plan.md) et les fichiers existants du projet ;
- l’historique Git de la branche `feature/rappels-reservation`.

Les dates des sessions sont reproduites en UTC, telles que retournées par l’historique local. Les
dates Git conservent le fuseau enregistré dans les commits.

## Limites d’attribution et de fidélité

- Les messages utilisateur reproduits dans les documents ci-dessous sont copiés tels qu’ils
  apparaissent dans les tours accessibles, y compris les fautes de frappe et formulations.
- Les réponses Copilot sont résumées lorsqu’elles ne sont pas nécessaires à la compréhension des
  demandes. Les résumés sont identifiés comme tels.
- Les sessions n’identifient pas de manière fiable un éventuel sous-agent ayant répondu. Les
  prompts d’invocation internes et transcriptions séparées de sous-agents n’ont pas été retrouvés.
- Les demandes utilisateur des étapes d’implémentation 1 à 4 sont retrouvées dans une seule session
  locale ; elles sont retranscrites dans [03 — Implémentation](03-implementation.md). Aucun prompt
  interne de délégation à un sous-agent n’a été retrouvé ni reconstitué.
- Cette collecte n’est pas nécessairement exhaustive de tous les espaces, machines ou services
  Copilot. L’absence d’un élément dans ces sources ne prouve pas qu’il n’a jamais existé.

## Documents

- [01 — Spécification](01-specification.md) : prompt initial et clarifications fonctionnelles.
- [02 — Planification](02-planification.md) : demande initiale de plan et retours de révision.
- [03 — Implémentation](03-implementation.md) : demandes retrouvées pour les étapes 1 à 4 et
  corrections de tests.
- [04 — Revue et corrections](04-revue-et-corrections.md) : prompts de revue, défauts observés et
  demandes correctives.
- [05 — Prompts internes d’agents](05-prompts-agents.md) : fichier laissé vide, car aucun prompt
  interne de délégation n’a été retrouvé.
- [Chronologie Git et Copilot](../chronologie-developpement.md) : sources, sessions et commits,
  sans attribuer un changement à un prompt sans preuve.

## Documents de référence existants

La [fiche](../fiche.md) et le [plan](../plan.md) restent les références fonctionnelles et
techniques. Ils ne sont pas recopiés dans le dossier des prompts.
