# Dossier des prompts — Avis et réputation des prêteurs

## Périmètre et méthode

Ce dossier distingue les messages Copilot conservés dans l’historique local des faits établis par Git. Un commit prouve des changements de fichiers à une date donnée; il ne prouve pas quel prompt les a causés.

Sources consultées :

- historique local Copilot disponible dans cette session, notamment les sessions « Cadrage fonctionnalité pour GearShare » (`e922d5a1-a279-4635-9544-0f2366080508`), « Plan technique pour avis sur prêteurs » (`5c4a8c9a-7ba4-4965-a448-c38da7ce4faa`) et « implémentation étape une plan.md » (`7920b638-0ef6-4ce9-9196-71285e37663e`);
- fichiers du projet, en particulier la [fiche](../avis.md), le [plan](../plan.md), les fichiers d’agents [planificateur](../../../../.github/agents/planificateur.agent.md) et [relecteur](../../../../.github/agents/relecteur.md), et le [retour d’expérience](../comptes-rendus/retour-experience-agents.md);
- historique Git et statuts de fichiers du dépôt.

Les dates des sessions et des tours sont reproduites en UTC, comme renvoyées par l’historique local. Les heures des commits sont données avec leur fuseau enregistré par Git.

## Limites d’attribution et de fidélité

- Les messages utilisateur reproduits dans les documents ci-dessous proviennent des tours Copilot accessibles et sont recopiés sans correction de leurs fautes ou formulations.
- Les réponses d’implémentation et de revue sont résumées lorsque leur texte complet ferait doublon avec la fiche ou le plan. Les synthèses sont identifiées comme telles; elles ne sont pas présentées comme des citations verbatim.
- Les métadonnées des conversations visibles n’identifient pas de manière fiable le sous-agent ayant produit chaque réponse. Les fichiers `planificateur.agent.md` et `relecteur.md` prouvent l’existence de ces profils dans le dépôt, pas à eux seuls leur invocation. Aucun fichier d’agent développeur ni transcript séparé de délégation développeur n’a été retrouvé.
- **Prompt original non retrouvé** : les éventuels messages internes de délégation aux sous-agents et leurs réponses séparées ne sont pas exposés par les sources accessibles. Les demandes utilisateur de planification et de revue, elles, sont disponibles.
- Aucune section « Reconstitution indicative — non vérifiée » n’est ajoutée : aucune reconstitution n’est nécessaire pour les éléments consignés.

Les recherches locales ont retrouvé trois sessions pertinentes. Une recherche indexée cloud n’a pas retourné de résultat; cela ne prouve pas l’absence d’autres historiques Copilot. Ce dossier ne prétend donc pas être une archive exhaustive de tous les espaces, machines ou services Copilot.

## Documents

- [01 — Spécification](01-specification.md) : découverte du besoin et décisions fonctionnelles.
- [02 — Planification](02-planification.md) : demande initiale, corrections et plan final.
- [03 — Implémentation](03-implementation.md) : demandes des étapes 1 à 4 et réponses consignées.
- [04 — Revue et corrections](04-revue-et-corrections.md) : prompt de revue, investigation des migrations et corrections post-revue.
- [Chronologie Git](../chronologie-developpement.md) : commits, fichiers et séparation entre faits Git et historique conversationnel.

## Documents de référence existants

La fiche et le plan complets restent les références fonctionnelles et techniques : [avis.md](../avis.md) et [plan.md](../plan.md). Ils ne sont pas recopiés ici.


