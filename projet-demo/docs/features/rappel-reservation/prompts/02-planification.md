# 02 — Planification

## Métadonnées

- **Date :** 2026-12-20.
- **Rôle observé :** session Copilot de préparation et révision du plan. Le transcript ne prouve pas
  à lui seul l’invocation d’un agent planificateur.
- **Source :** session locale `98c24fae-8326-4bdb-868b-0eaca504a742`, tours en UTC.
- **Références :** [fiche.md](../fiche.md) et [plan.md](../plan.md).

## Prompts utilisateur exacts retrouvés

### Tour 0 — 2026-12-20 11:08:50 UTC

```text
Je souhaite maintenant passer à l'étape de planification de la fonctionnalité **rappels de réservation** de GearShare.

La fiche fonctionnelle est disponible ici :

`docs/features/rappels-reservation/fiche.md`

Le template de planification est disponible ici :

`docs/templates/plan-implementation.md`

### Ta mission
Tu dois produire un plan d'implémentation détaillé, progressif et réalisable, en respectant les instructions de `AGENTS.md`.

### 1. Analyser la fiche fonctionnelle
Commence par lire intégralement la fiche.

Identifie :

- Les user stories.
- Tous les critères d'acceptation.
- Les critères de refus.
- Les contraintes fonctionnelles.
- Les décisions prises dans la section « Options et compromis ».
- Les éventuels prérequis techniques.
Ne modifie pas la fiche et ne remets pas en question les décisions déjà validées sans expliquer précisément pourquoi.

### 2. Explorer le code existant
Avant de proposer des étapes, examine les parties concernées du projet :

- Modèle Reservation et ses relations.
- Repository et service des réservations.
- Routes backend associées.
- Authentification et identification de l'utilisateur connecté.
- Templates et routes frontend des espaces personnels.
- Tests existants sur les réservations.
Vérifie ce qui existe réellement et identifie les éventuels prérequis manquants.

Privilégie la réutilisation de l'architecture existante plutôt que l'introduction de nouveaux mécanismes.

### 3. Construire le plan d'implémentation
Utilise le template `docs/features/plan-implementation.md`.

Découpe le développement en étapes courtes, indépendantes et cohérentes.

Respecte les principes suivants :

- Commencer par les éventuelles modifications de base de données si elles sont nécessaires.
- Respecter l'ordre des dépendances entre backend et frontend.
- Séparer les responsabilités entre repository, service, routes et interface.
- Prévoir les tests associés à chaque étape.
- Prévoir une vérification exécutable pour chaque étape.
- Ne pas introduire de fonctionnalités hors du MVP.
- Ne pas modifier une migration déjà appliquée.
Pour chaque étape, précise :

- L'objectif.
- Les fichiers concernés.
- Les modifications attendues.
- Les tests à créer ou à adapter.
- La commande permettant de vérifier le fonctionnement.

### 4. Traçabilité
Construis un tableau de traçabilité reliant chaque critère d'acceptation de la fiche à une ou plusieurs étapes du plan et aux tests correspondants.

Aucun critère ne doit être oublié, y compris les cas de refus.

### 5. Points de vigilance
Vérifie notamment :

- Que les rappels concernent uniquement les réservations pertinentes selon leur statut.
- Que les dates sont correctement interprétées.
- Que les rappels sont adaptés au rôle de l'utilisateur : emprunteur ou prêteur.
- Qu'un utilisateur ne peut pas consulter les réservations privées d'un autre utilisateur.
- Que les réservations passées, annulées ou terminées sont correctement gérées.
- Que les calculs de durée et de jours restants sont cohérents.
Ne pars pas du principe que ces règles sont déjà implémentées : vérifie le code.

### 6. Livrable
Enregistre le plan dans :

`docs/features/rappels-reservation/plan.md`

Ne commence aucune implémentation.

Présente-moi d'abord les éventuels problèmes détectés dans la fiche ou dans l'architecture existante, puis le plan complet.

Je souhaite pouvoir relire et comprendre chaque étape avant de valider le plan.

Laisse le statut du plan à « à valider ». Ne prends aucune décision fonctionnelle supplémentaire à ma place.
```

### Tour 1 — 2026-12-20 11:14:37 UTC

```text
J'ai relu ton plan d'implémentation. Il est globalement cohérent, mais je souhaite clarifier quelques points avant de le valider.

1. Pour la gestion des dates, je souhaite utiliser le fuseau horaire `Europe/Paris` comme référence pour déterminer la date du jour. Les tests doivent pouvoir injecter une date de référence afin de ne pas dépendre de la date réelle.
2. Clarifie la distinction entre les trois situations : début imminent, fin imminente et prêt à clôturer. Vérifie que les conditions de calcul ne se chevauchent pas de manière incohérente et que les limites calendaires sont correctement couvertes par les tests.
3. Pour le frontend, assure-toi que la transformation de la page d'accueil en tableau de bord ne casse pas l'accès au catalogue, aux annonces et aux autres fonctionnalités existantes.
4. Vérifie que chaque critère d'acceptation possède une couverture de test pertinente, sans multiplier inutilement les tests redondants.
5. Vérifie une dernière fois que chaque étape peut être implémentée et testée indépendamment, et que les fichiers concernés correspondent bien à l'architecture existante.
Mets à jour `docs/features/rappel-reservation/plan.md` en conservant le statut « à valider ».

Ne commence aucune implémentation et explique-moi les modifications apportées.
```

## Résultat documentaire

Le plan existant indique le statut « à valider » et détaille les étapes, critères et vérifications.
La session Copilot ne certifie pas que les commandes du plan ont ensuite été exécutées.
