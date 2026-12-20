# Fiche feature — Rappels de réservation

**Statut** : Validé  
**Auteurs** : Camille Fahy
**Date** : 2026-12-20

## 1. Le problème

Les utilisateurs connaissent les dates de leurs réservations, mais ne disposent pas d’une vue d’ensemble pour suivre les débuts et les fins de prêt. Une échéance peut ainsi être perdue de vue. L’emprunteur risque de ne pas disposer de l’objet au moment où il en a besoin ; le prêteur risque de manquer l’occasion de le louer ou de tarder à clôturer le prêt.

Le besoin a été exprimé par le porteur du projet. Aucune mesure d’usage ou enquête quantifiée n’est connue à ce stade.

## 2. L’hypothèse et la métrique

> Si le tableau de bord présente les échéances des réservations actives des utilisateurs, alors emprunteurs et prêteurs suivront mieux les débuts et fins de prêt, et les réservations échues seront clôturées plus rapidement.

- **Métrique** : suivre l’évolution du nombre et de la proportion de réservations encore actives après leur date de fin. Les dates de fin et l’horodatage de clôture existent déjà. Cette mesure ne permet toutefois pas de savoir si un rappel a été vu ; aucune instrumentation de consultation n’est prévue dans le MVP.

## 3. Les utilisateurs concernés

- **Emprunteur** : consulter les débuts et fins proches de ses réservations, ainsi que les réservations échues.
- **Prêteur** : consulter les échéances de toutes les réservations de ses objets, identifier les emprunteurs et clôturer les prêts échus.

## 4. User stories et critères d’acceptation

### US-01 — Consulter ses rappels de réservation

En tant qu’emprunteur connecté, je veux consulter sur mon tableau de bord les échéances de mes réservations confirmées afin de suivre les débuts et fins de mes prêts.

```text
AC-01.1  Given une réservation active qui commence dans exactement sept jours
         When  l'emprunteur consulte le tableau de bord
         Then  un rappel de début est affiché avec l'objet et les dates de la réservation

AC-01.2  Given une réservation active qui commence dans un délai compris entre
               zéro et sept jours inclus
         When  l'emprunteur consulte le tableau de bord
         Then  le nombre de jours avant le début est affiché

AC-01.3  Given une réservation active dont la date de début est aujourd'hui
         When  l'emprunteur consulte le tableau de bord
         Then  le libellé « Commence aujourd'hui » est affiché

AC-01.4  Given une réservation active en cours, dont la date de fin n'est pas passée
         When  l'emprunteur consulte le tableau de bord
         Then  le nombre de jours restant avant la fin est affiché

AC-01.5  Given une réservation active dont la date de fin est aujourd'hui
         When  l'emprunteur consulte le tableau de bord
         Then  le libellé « Se termine aujourd'hui » est affiché

AC-01.6  Given une réservation active dont la date de fin est passée
         When  l'emprunteur consulte le tableau de bord
         Then  un rappel indiquant que le prêt est à clôturer est affiché
               sans action de clôture pour l'emprunteur

AC-01.7  Given une réservation annulée ou terminée
         When  l'emprunteur consulte le tableau de bord
         Then  aucun rappel concernant cette réservation n'est affiché

AC-01.8  Given une réservation active qui commence dans plus de sept jours
         When  l'emprunteur consulte le tableau de bord
         Then  aucun rappel de début concernant cette réservation n'est affiché

AC-01.9  Given un emprunteur qui n'a aucune réservation active correspondant
               aux périodes de rappel
         When  il consulte le tableau de bord
         Then  aucune section de rappels n'est affichée
```

### US-02 — Consulter et clôturer les prêts échus

En tant que prêteur connecté, je veux voir les échéances des réservations de mes objets et pouvoir clôturer un prêt échu afin de tenir leur statut à jour.

```text
AC-02.1  Given des réservations actives sur les objets du prêteur
         When  celui-ci consulte le tableau de bord
         Then  les rappels pertinents affichent l'objet, ses dates et le nom affiché
               de l'emprunteur

AC-02.2  Given plusieurs rappels, dont un ou plusieurs prêts échus
         When  le prêteur consulte le tableau de bord
         Then  les rappels à clôturer apparaissent en premier
               et les autres sont ordonnés par échéance la plus proche

AC-02.3  Given un prêt actif dont la date de fin est passée depuis au moins un jour
               et son prêteur
         When  le prêteur utilise l'action « Clôturer »
         Then  le prêt passe au statut terminé et n'apparaît plus dans les rappels

AC-02.4  Given un prêt actif dont la date de fin est aujourd'hui ou à venir
               et son prêteur
         When  celui-ci tente de le clôturer depuis l'interface ou l'API
         Then  la clôture est refusée avec un conflit d'état (409)

AC-02.5  Given un prêt échu et son emprunteur
         When  celui-ci tente de le clôturer
         Then  l'action est refusée avec le statut 403

AC-02.6  Given un prêt échu et un utilisateur qui n'est ni son prêteur
               ni son emprunteur
         When  cet utilisateur consulte le tableau de bord ou tente de le clôturer
         Then  le prêt n'est pas exposé dans son tableau de bord
               et la clôture est refusée avec le statut 403
```

### US-03 — Accéder au tableau de bord sans exposer de rappels aux visiteurs

En tant qu’utilisateur, je veux accéder aux rappels uniquement après connexion afin que mes réservations ne soient visibles que par les personnes concernées.

```text
AC-03.1  Given un utilisateur connecté
         When  il consulte la page d'accueil
         Then  le tableau de bord et ses rappels lui sont présentés

AC-03.2  Given un visiteur non connecté
         When  il consulte la page d'accueil
         Then  il est dirigé vers le catalogue public et aucun rappel privé
               ne lui est présenté

AC-03.3  Given une demande anonyme à l'API des rappels
         When  la demande est traitée
         Then  elle est refusée avec le statut 401

AC-03.4  Given une réservation qui n'existe pas
         When  son propriétaire tente de la clôturer
         Then  la ressource est signalée comme introuvable avec le statut 404

AC-03.5  Given une réservation qui n'est pas active
         When  son prêteur tente de la clôturer
         Then  l'action est refusée avec le statut 409
```

## 5. Hors périmètre

- Notifications automatiques, courriels, notifications push et tâches planifiées.
- Rappels concernant les réservations annulées ou terminées.
- Rappels de début pour les réservations qui commencent dans plus de sept jours.
- Création d’un nouveau statut « confirmée » : pour le MVP, le statut existant `active` signifie confirmé.
- Modification du processus de réservation ou ajout d’une étape d’approbation du prêteur.
- Tableau de bord général comportant d’autres indicateurs ou fonctionnalités sans lien avec les rappels.

## 6. Évaluation technique

### 6.1. Impacts par couche

| Couche | Impact |
|---|---|
| Base de données (tables, contraintes, migration) | Aucun changement de schéma ni migration attendu. Le modèle a déjà les dates, les statuts `active`, `annulee` et `terminee`, ainsi qu’un horodatage de clôture. |
| Modèle métier (règles, où elles sont vérifiées) | Calculer dynamiquement les rappels à partir des dates et du statut. Le service de clôture doit refuser la clôture tant que la date courante n’est pas postérieure à `date_fin`. |
| API (routes, codes de statut) | Ajouter un accès authentifié qui regroupe les réservations pertinentes où l’utilisateur est emprunteur ou prêteur, avec les informations nécessaires aux cartes de rappel. La clôture anticipée doit retourner un conflit (409). Les erreurs d’authentification, d’autorisation et de ressource absente suivent les conventions existantes : 401, 403 et 404. |
| Autorisation (qui a le droit de quoi) | Un utilisateur ne voit que les réservations dont il est emprunteur ou propriétaire du matériel. Les deux rôles peuvent voir les rappels ; seul le prêteur peut clôturer une réservation, et seulement après sa date de fin. Le nom de l’emprunteur est affiché au prêteur, pas son adresse électronique. |
| Frontend (écrans, formulaires) | La page d’accueil affiche le tableau de bord aux utilisateurs connectés. Les visiteurs non connectés conservent l’accès au catalogue public. Le tableau de bord affiche les rappels et l’action de clôture appropriée. Le catalogue reste accessible séparément. |
| Prérequis absents de l'existant | Il n’existe pas actuellement de tableau de bord personnel ni de route permettant de lister ensemble les réservations empruntées et celles des objets possédés. Les réservations du prêteur sont consultables objet par objet. L’accueil redirige aujourd’hui vers le catalogue. Le modèle `active` est créé directement et correspondra à « confirmé » dans le MVP. |

Éléments existants vérifiés : `modèle Reservation`, `service Reservation`, `routes backend des réservations`, `client API du frontend` et `accueil frontend`.

### 6.2. Risques

- **Sécurité** : l’agrégation des réservations doit être limitée aux réservations de l’utilisateur connecté. Le nom de l’emprunteur ne doit être retourné qu’au prêteur concerné. La vérification de date de clôture doit être faite côté service, pas seulement en masquant le bouton.
- **Données existantes** : aucun changement de données attendu. Les réservations `active` existantes seront considérées confirmées.
- **Performance** : le tableau de bord doit récupérer tous les rappels pertinents, pas seulement la première page d’historique. La requête doit cibler les réservations actives utiles au calcul plutôt que charger l’historique complet. Les rappels sont calculés à la consultation ; aucune tâche périodique n’est requise.

### 6.3. Taille estimée

**M** — la fonctionnalité traverse le backend et le frontend : agrégation sécurisée de réservations pour les deux rôles, calcul des états de rappel, tableau de bord et validation de la date de clôture dans le service. Aucun changement de schéma ni système de notification n’est prévu.

## 7. Options et compromis

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Où présenter les rappels ? | Tableau de bord à l’accueil pour les utilisateurs connectés, catalogue pour les visiteurs | Rappels ajoutés au catalogue existant | A car meilleur expérience pour les utilisateurs|
| Quelle réservation est considérée confirmée ? | Le statut existant `active` | Ajouter un statut distinct « confirmée » | A car plus simple pour le mvp |
| Quand afficher le rappel de début ? | Dans les sept jours, jour situé exactement à sept jours inclus | Pour toutes les réservations futures | A car tableau de bord moins encombré|
| Quand afficher l’action de clôture ? | À partir du lendemain de la date de fin | Dès la date de fin ou avant | A car le modèle de données ne contient pas l'heure |
| Qui peut clôturer le prêt ? | Le prêteur uniquement | Le prêteur et l’emprunteur | A car c'est déjà ce qui est implémenté |
| Que montrer lorsque l’échéance est aujourd’hui ? | « Commence aujourd’hui » / « Se termine aujourd’hui » | « 0 jour restant » | A|
| Quelles informations inclure dans les rappels ? | Objet et dates ; nom affiché de l’emprunteur visible par le prêteur | Dates uniquement | A, meilleure expérience pour l'utilisateur|
| Comment ordonner les rappels ? | Clôtures en premier, puis échéances les plus proches | Ordre chronologique sans priorité aux clôtures | A, plus visuel pour l'utilisateur|
| Quel mode de rappel ? | Affichage dynamique dans l’espace personnel uniquement | Ajouter des notifications automatiques | A |

## 8. MVP et itérations suivantes

- **MVP** : US-01, US-02 et US-03. Tableau de bord authentifié, rappels dynamiques pour les réservations `active`, échéance de début à sept jours inclus, compte à rebours pendant le prêt, rappel « à clôturer » après la date de fin, action de clôture réservée au prêteur et refusée par le serveur avant le lendemain de cette date.
- **V2** : aucune évolution définie à ce stade.
- **Plus tard / backlog** : courriels, notifications push ou rappels automatiques, si le besoin est confirmé.

## 9. Questions ouvertes

- Aucune question fonctionnelle ouverte à ce stade. 