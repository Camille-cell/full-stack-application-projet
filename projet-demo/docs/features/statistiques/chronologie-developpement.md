# Chronologie du développement — Statistiques personnelles

## Méthode et limites

Cette chronologie rapproche les conversations locales Copilot accessibles et les commits visibles
sur la branche `features/statistiques`. Un prompt décrit une demande, mais ne prouve pas à lui seul
qu’elle a été exécutée. Les commits attestent des fichiers enregistrés, pas de leur attribution à un
prompt. Les dates des conversations sont en UTC ; les heures Git conservent le fuseau des commits.

## Conversations Copilot accessibles

| Date (UTC) | Session locale | Étape observée |
|---|---|---|
| 2026-12-20 15:33–16:20 | `c279d7e6-6522-4960-a1a4-0629d31d3d02` | Cadrage fonctionnel, échanges sur les compteurs, les objets affichés, les états vides et validation de la fiche. Voir [01 — Spécification](prompts/01-specification.md). |
| 2026-12-20 17:51–17:53 | `3f9a9bec-3472-4e0b-871a-8ce9b42b71c0` | Demande de planification et clarification : afficher tous les objets possédés. Voir [02 — Planification](prompts/02-planification.md). |
| 2026-12-20 18:07–19:01 | `a5d83da4-9f0c-43ff-bd86-ae08b04c8a7d` | Demandes d’implémentation par étapes, corrections ciblées, puis demandes de présentation et d’amélioration visuelle. Les tests devaient être exécutés manuellement par l’utilisateur. Voir [03 — Implémentation](prompts/03-implementation.md). |
| 2026-12-20 19:30 | `0120c153-476e-433a-bc03-08875904f245` | Demande de relecture de branche ; quatre lacunes de tests et un risque de N+1 ont été rapportés. Voir [04 — Revue et corrections](prompts/04-revue-et-corrections.md) et le [compte rendu technique](comptes-rendus/revue-technique.md). |

Les demandes utilisateur sont conservées dans le dossier [prompts](prompts/README.md). Aucun prompt
distinct d’invocation d’un sous-agent ni aucune transcription de sous-agent n’ont été retrouvés.

## Suivi correctif après revue

Le 2026-12-20, les quatre constats de la revue ont fait l’objet de corrections locales et de tests
complémentaires. Le chargement anticipé de `Item.owner`, les cas `annulee`/autre propriétaire, la
suppression réelle d’un utilisateur et les erreurs frontend statistiques/objets/rappels sont
documentés dans le [compte rendu technique](comptes-rendus/revue-technique.md).

La vérification `git diff --check` a réussi. Les tests backend n’ont pas démarré, faute de commande
`docker` disponible ; le lancement des tests frontend a été refusé. Les suites restent à exécuter,
et aucune validation complète ni absence de régression n’est affirmée.

## Commits Git vérifiés

| Date Git | Commit | Sujet | Faits attestés |
|---|---|---|---|
| 2026-12-20 19:03:09+01:00 | `ebc38f5` | `ajout de la fiche et du plan d'implémentation` | Ajoute la fiche fonctionnelle et le plan dans `docs/features/statistiques/`. |
| 2026-12-20 19:35:42+01:00 | `976f28f` | `implémentation de l'étape3` | Ajoute l’API dashboard et les agrégations, ainsi que l’intégration de la liste des objets personnels ; modifie les tests et la fiche. |
| 2026-12-20 19:44:04+01:00 | `5de7781` | `implémentation de l'étape 4` | Intègre les données au dashboard frontend et modifie ses tests. |
| 2026-12-20 20:02:38+01:00 | `807b6ca` | `amélioration du style du dashboard` | Modifie le plan et harmonise le style du dashboard et des pages frontend associées. |

Les commits antérieurs à `ebc38f5` visibles dans l’historique de la branche concernent d’autres
fonctionnalités et ne sont pas attribués ici au développement des statistiques.

## Séparation des sources

La [fiche](fiche.md) et le [plan](plan.md) sont les références fonctionnelle et technique. Les
conversations consignent les demandes retrouvées. Git établit les modifications commitées. Les
résultats de tests ne sont pas certifiés par cette chronologie ; les limites de validation sont
décrites dans le [compte rendu technique](comptes-rendus/revue-technique.md).
