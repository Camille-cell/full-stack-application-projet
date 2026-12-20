# 01 — Spécification

## Source

- **Session locale** : `c279d7e6-6522-4960-a1a4-0629d31d3d02`.
- **Date** : 2026-12-20, environ 15:33–16:20 UTC.
- **Source consultée** : messages utilisateur de l’historique local.

## Demande initiale (extrait)

> Je souhaite ajouter une nouvelle fonctionnalité à GearShare : **des statistiques personnelles sur
> le dashboard utilisateur**.
>
> Je veux que tu m'accompagnes dans la définition fonctionnelle de cette fonctionnalité avant de
> rédiger sa fiche.

La demande complète sollicitait d’abord l’analyse du dashboard, des modèles, des routes, services et
repositories, sans modifier de fichier. Elle demandait ensuite un cadrage interactif, une synthèse à
faire valider avant rédaction, puis une fiche dans `docs/features/statistiques-dashboard/fiche.md`,
inspirée de celle des rappels de réservation. Elle interdisait de commencer l’implémentation et de
créer une migration.

## Clarifications retrouvées

Les réponses utilisateur accessibles comprennent notamment :

- « Je souhaite principalement mettre en avant l'activité de prêt et d'emprunt, avec des
  statistiques adaptées aux deux rôles. Je préfère une première version simple, avec des indicateurs
  cumulés plutôt que des statistiques mensuelles. La réputation pourra être envisagée dans une
  évolution ultérieure. »
- « je préfère la première règle »
- « on peut compter le nombre de reservation et le nombre d'objet différents possédés »
- « ces quatre compteurs séparés sont une bonne option »
- « tu dois en effet compter tous les objets »
- « Oui on peut faire une carte sans graphique, est ce qu'on peut aussi ajouter la liste des objets
  possédés simplement ? »
- « oui c'est pafait un lien qui pointe vers la fiche objet »
- « une carte à zéro et un message est une bonne option »
- « On peut compter seulement à partir des données encore présentes »
- « je valide cette synthèse, tu peux rédiger la fiche »

La formulation initiale proposait également de vérifier les statuts, les suppressions, l’isolation des
données, les états sans activité et la gestion des erreurs avant de finaliser les critères.

## Résultat documentaire

La fiche actuelle est [fiche.md](../fiche.md). Son contenu a ensuite été ajusté et complété dans les
commits ; cette transcription ne remplace pas la version validée du document.

Le prompt initial complet est conservé dans l’historique local de la session indiquée ci-dessus ; le
présent fichier en donne les objectifs et les décisions retrouvées sans prétendre être une copie
intégrale du message.
