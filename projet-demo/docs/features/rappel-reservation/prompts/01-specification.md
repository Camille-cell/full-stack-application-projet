# 01 — Spécification fonctionnelle

## Métadonnées

- **Date de la conversation :** 2026-12-20.
- **Rôle observé :** session Copilot de cadrage fonctionnel ; le transcript ne confirme pas
  l’intervention d’un agent spécialisé.
- **Source :** session locale « Je souhaite développer une nouvelle fonctionnalité pour mon
  application GearShare », `e90fc18e-db48-4749-9623-811fb96e8aee`, tours horodatés en UTC.
- **Objectif :** explorer le besoin de rappels de réservation, puis préparer une fiche après
  validation des décisions.
- **Fichier de référence :** [fiche.md](../fiche.md).

## Messages utilisateur exacts retrouvés

Les messages suivants sont reproduits tels qu’ils figurent dans les tours accessibles.

### Tour 0 — 2026-12-20 09:44:45 UTC

```text
Je souhaite développer une nouvelle fonctionnalité pour mon application GearShare : **les rappels de réservation**.

Je veux que tu m'accompagnes dans la conception de cette fonctionnalité en utilisant le skill `fiche-feature`.

## 1. Mon idée de départ
GearShare est une application de prêt et de location d'objets entre utilisateurs.

Je souhaite améliorer le suivi des réservations en permettant aux utilisateurs de visualiser les échéances importantes de leurs prêts.

Voici mon intuition initiale :

- L'emprunteur pourrait voir le nombre de jours restants avant le début de sa réservation.
- L'emprunteur pourrait être informé du temps restant avant la fin de sa réservation.
- Le prêteur pourrait consulter les prochaines réservations de ses objets et leurs échéances.
Pour le MVP, je souhaite privilégier des rappels affichés directement dans l'espace personnel, calculés dynamiquement à partir des dates de réservation. Je ne souhaite pas développer de notifications automatiques, d'emails ou de tâches planifiées pour le moment.

## 2. Ta mission : me guider dans la conception
Je ne veux pas que tu rédiges immédiatement la fiche fonctionnelle à ma place.

Je veux que tu m'accompagnes comme le ferait un développeur expérimenté qui m'aide à cadrer une fonctionnalité.

Pour cela :

1. Commence par me poser des questions sur le problème rencontré par les utilisateurs. Aide-moi à distinguer le besoin réel de la solution envisagée.
2. Avance progressivement, en posant une série de questions à la fois, sans me submerger.
3. Aide-moi à identifier les utilisateurs concernés, leurs besoins et les différents scénarios d'utilisation.
4. Fais-moi réfléchir aux cas limites et aux cas de refus : réservation annulée, terminée, inexistante, dates dépassées, utilisateur non connecté, distinction entre prêteur et emprunteur, etc.
5. Aide-moi à définir précisément ce qui appartient au MVP et ce qui doit rester hors périmètre.
6. Si mes réponses sont imprécises ou incohérentes, explique-moi pourquoi et propose-moi des pistes de réflexion sans décider systématiquement à ma place.

## 3. Exploration technique
Une fois le besoin fonctionnel suffisamment cadré, explore le code existant de GearShare.

Respecte les instructions de `AGENTS.md` et examine notamment :

- Le modèle Reservation et ses attributs.
- Les statuts possibles d'une réservation.
- Les services, repositories et routes associés.
- Les espaces personnels existants du prêteur et de l'emprunteur.
- Les possibilités de réutilisation des fonctionnalités existantes.
Signale les prérequis techniques manquants et les éventuelles difficultés. Ne suppose pas qu'une fonctionnalité existe sans avoir vérifié le code.

## 4. Rédaction de la fiche
Lorsque nous aurons terminé le cadrage et que j'aurai validé les choix fonctionnels :

- Complète `docs/templates/fiche-feature.md`.
- Enregistre la fiche dans `docs/features/rappels-reservation/fiche.md`.
- Formule des user stories accompagnées de critères d'acceptation précis, y compris des critères de refus.
- Dans la section « Options et compromis », propose plusieurs possibilités et laisse la colonne « Décision » vide pour que je puisse trancher.
Ne commence aucune implémentation et ne rédige aucun plan technique à cette étape.

**Important : je veux participer activement aux décisions de conception et comprendre les choix effectués. Ton rôle est de me guider et de m'aider à raisonner, pas de faire les choix à ma place.**

Commence maintenant par la première série de questions. [fiche-feature.md](file:///run/media/camille/Acer/Users/camil/Documents/GitHub/full-stack-application-projet/projet-demo/docs/template/fiche-feature.md)
```

### Tour 1 — 2026-12-20 09:51:49 UTC

```text
Actuellement, il ne se passe rien quand un utilisateur perd une échance de réservation L'emprunteur est géné car s'il a besoin d'un objet, il ne peut pas obtenir l'objet dont il a besoin, le prêteur lui manque l'occasion de gagner de l'argent. Les utilisateurs ont la date à laquelle ils ont réserver mais j'aimerai que le délais avant le début de la réservation leur soit affiché sous la forme d'une notification quand ils sont connecté, ou si la resvation à commncé le délais avant la fin que ce soit pour l'emprunteur ou le prêteur. Si aucune réservation n'est en cours, rien ne s'affiche pour ne pas surchager l'écran
```

### Tour 2 — 2026-12-20 10:17:30 UTC

```text
Seulement les réservations confirmées doivent bénéficier de rappel, si elle est annulé ou terminer il ne doit pas voir de rappel. Le temps restant doit être affiché pour l'emprunteur et le prêteur, si la reservation est passé. Je veux voirtoutes les échéances au même endroit sur la page d'accueil
```

### Tour 3 — 2026-12-20 10:27:55 UTC

```text
La réservation passé signifie qu"e la date de fin est passée, sila fin est passée mais qu'elle est toujours confimé on peut afficher un rappel "cloturer". Je veux mettre un rappel quand la reservation commence dans moins de une semaine.
```

### Tour 4 — 2026-12-20 10:34:36 UTC

```text
Il inclut le jour situé exactement affiché à sept jour. Pour une reservation en cours, il doit rester afficher avec le temps retant pendant la durée de la reservation. Cloturer est une action à réaliser dans l'interface, le rappel doit indiquer de faire la cloturze. Le prêtzeur doit cloturer la reservation
```

### Tour 5 — 2026-12-20 10:45:32 UTC

```text
On peut considérer une réservation active comme confirmé. Je veux bien faire un tableau de bord si cela n'implique pas trop de modification, sinon pour le mvp on peut garder comme page d'accueil le catalogue. Un affichage en nombre de jour convient. Clôturer doit être proposé uniquement après la date de fin
```

### Tour 6 — 2026-12-20 10:47:38 UTC

```text
la première approche me convient très bien. Le fait que le serveur refuse la cloture est aussi une bonne décision. Oui l'action doit être permise le lendemain
```

### Tour 7 — 2026-12-20 10:49:50 UTC

```text
Commence aujourd’hui » et « Se termine aujourd’hui est bien comme libellé. le fait que chaque rappel affiche l’objet et ses dates, avec les échéances les plus proches en premier et les réservations à clôturer en tête est parfait. Oui, on peut afficher le nom de l'emprunteur pour le prêteur
```

## Décisions fonctionnelles consignées

Les clarifications retrouvées portent notamment sur les réservations `active`, l’affichage dynamique
sur l’espace personnel, la fenêtre de début de sept jours avec J+7 inclus, les rappels pendant le
prêt, la clôture réservée au prêteur à partir du lendemain de la fin, le nom de l’emprunteur affiché
au prêteur et le tri des échéances avec les prêts à clôturer en tête. La fiche validée reste la
référence complète ; cette section ne remplace pas ses critères d’acceptation.
