# Fiche feature — Statistiques personnelles sur le dashboard

**Statut** : Validé  
**Auteurs** : Camille Fahy  
**Date** : 2026-12-20

## 1. Le problème

Le tableau de bord présente actuellement des rappels de réservation, mais ne donne pas à l’utilisateur de vue synthétique de son activité de prêt et d’emprunt, ni du nombre d’objets qu’il possède.

Les utilisateurs ne peuvent donc pas facilement distinguer leurs emprunts des prêts réalisés sur leurs objets ou connaître l’état de leur inventaire.

## 2. L’hypothèse et la métrique

> Si le tableau de bord présente les volumes cumulés de prêts et d’emprunts, ainsi que l’inventaire de l’utilisateur, celui-ci pourra mieux comprendre son activité sur GearShare.

Le MVP affiche cinq indicateurs :

1. emprunts actifs ;
2. emprunts terminés ;
3. prêts actifs ;
4. prêts terminés ;
5. objets possédés.

Aucune instrumentation de consultation ni mesure d’impact produit n’est prévue dans ce MVP.

## 3. Les utilisateurs concernés

- **Emprunteur** : consulter ses réservations actives et terminées.
- **Prêteur** : consulter les réservations actives et terminées concernant ses objets, ainsi que la liste de ses objets.
- **Utilisateur sans activité** : voir les indicateurs à zéro et un message lorsque sa liste d’objets est vide.

## 4. User stories et critères d’acceptation

### US-01 — Consulter ses statistiques d’activité

En tant qu’utilisateur connecté, je veux consulter séparément mes emprunts et mes prêts afin de comprendre mon activité sur GearShare.

```text
AC-01.1  Given un utilisateur connecté ayant des réservations comme emprunteur
               et comme propriétaire d'objets
         When  il consulte le tableau de bord
         Then  les emprunts et les prêts sont comptés séparément dans quatre
               indicateurs : actifs et terminés pour chacun des deux rôles

AC-01.2  Given une réservation dont l'utilisateur est l'emprunteur
         When  les statistiques sont calculées
         Then  cette réservation est comptée dans ses emprunts selon son statut

AC-01.3  Given une réservation associée à un objet appartenant à l'utilisateur
         When  les statistiques sont calculées
         Then  cette réservation est comptée dans ses prêts selon son statut

AC-01.4  Given une réservation au statut « active », qu'elle soit à venir,
               en cours ou échue mais non clôturée
         When  les statistiques sont calculées
         Then  elle est comptée comme active et non comme terminée

AC-01.5  Given une réservation au statut « terminee »
         When  les statistiques sont calculées
         Then  elle est comptée comme terminée et non comme active

AC-01.6  Given une réservation au statut « annulee »
         When  les statistiques sont calculées
         Then  elle n'est comptée dans aucun des quatre indicateurs d'activité

AC-01.7  Given plusieurs réservations associées au même objet
         When  les statistiques sont calculées
         Then  chaque réservation est comptée séparément dans l'indicateur
               correspondant à son rôle et à son statut

AC-01.8  Given des réservations associées à des objets ou utilisateurs supprimés
               et donc absentes de la base
         When  les statistiques sont calculées
         Then  ces réservations ne sont pas incluses dans les compteurs
```

### US-02 — Consulter ses objets possédés

En tant que prêteur, je veux voir le nombre et la liste de mes objets afin d’accéder facilement à leurs fiches.

```text
AC-02.1  Given un utilisateur possédant des objets disponibles et indisponibles
         When  il consulte le tableau de bord
         Then  l'indicateur « Objets possédés » compte tous ses objets distincts,
               sans filtrer selon leur disponibilité

AC-02.2  Given un utilisateur possédant un ou plusieurs objets
         When  il consulte la liste de ses objets sur le tableau de bord
         Then  chaque objet apparaît avec son titre, son état de disponibilité
               et un lien vers sa fiche objet

AC-02.3  Given un utilisateur ne possédant aucun objet
         When  il consulte le tableau de bord
         Then  l'indicateur « Objets possédés » affiche zéro et un message
               indique que la liste est vide
```

### US-03 — Afficher les statistiques sur le tableau de bord

En tant qu’utilisateur connecté, je veux consulter mes statistiques sous une forme simple afin de les comprendre rapidement.

```text
AC-03.1  Given un utilisateur connecté
         When  il consulte le tableau de bord
         Then  les cinq indicateurs sont présentés sous forme de cartes,
               sans graphique, sous le titre du tableau de bord

AC-03.2  Given un utilisateur sans réservation active ou terminée
         When  il consulte le tableau de bord
         Then  les quatre indicateurs d'activité affichent zéro

AC-03.3  Given le tableau de bord contenant les statistiques et la liste des objets
         When  il est affiché
         Then  les sections apparaissent dans cet ordre : statistiques,
               objets possédés, rappels de réservation

AC-03.4  Given le tableau de bord affichant les nouvelles statistiques
         When  l'utilisateur consulte ses rappels
         Then  le fonctionnement existant des rappels est conservé
```

### US-04 — Consulter uniquement ses propres données

En tant qu’utilisateur, je veux que mes statistiques et mes objets restent privés afin que seul mon compte puisse les consulter.

```text
AC-04.1  Given un utilisateur authentifié
         When  il consulte ses statistiques et ses objets
         Then  seules les réservations où il est emprunteur ou propriétaire
               de l'objet, et les objets qui lui appartiennent, sont retournés

AC-04.2  Given une requête anonyme à toute nouvelle route API privée nécessaire
         When  elle est traitée
         Then  elle est refusée avec le statut 401

AC-04.3  Given un utilisateur tentant de consulter les statistiques ou les objets
               d'un autre utilisateur
         When  il effectue cette demande
         Then  aucune donnée de cet autre utilisateur ne lui est retournée
```

### US-05 — Gérer les erreurs de récupération

En tant qu’utilisateur, je veux être informé lorsqu’une récupération échoue afin qu’une erreur ne soit pas présentée comme une statistique à zéro.

```text
AC-05.1  Given une erreur lors de la récupération des statistiques ou des objets
         When  le tableau de bord traite cette erreurcinq
         Then  l'erreur est présentée selon le comportement global existant
               et les données manquantes ne sont pas remplacées par des zéros

AC-05.2  Given une erreur d'authentification 401
         When  le frontend reçoit cette erreur
         Then  il applique le comportement existant de redirection vers la connexion
               et de suppression du cookie d'authentification
```

## 5. Hors périmètre

- Statistiques mensuelles, graphiques et évolution dans le temps.
- Réputation, avis reçus ou moyenne des notes.
- Revenus, paiements ou estimation financière des prêts.
- Conservation de statistiques historiques après suppression d’un objet ou d’un utilisateur.
- Liste des objets empruntés distincts ; les indicateurs d’emprunts et de prêts comptent des réservations.
- Modification ou remplacement des rappels de réservation existants.

## 6. Évaluation technique

### 6.1. Impacts par couche

| Couche | Impact |
|---|---|
| Base de données (tables, contraintes, migration) | Aucun changement de schéma ni migration attendu. Les tables existantes fournissent les réservations, leurs statuts, les relations d’emprunteur et de propriétaire, ainsi que les objets possédés. |
| Modèle métier (règles, où elles sont vérifiées) | Compter les réservations à partir du statut enregistré : `active` pour les réservations actives, `terminee` pour les terminées ; exclure `annulee`. Les réservations actives incluent celles à venir et celles échues mais non clôturées. |
| API (routes, codes de statut) | Les routes existantes ne fournissent pas l’agrégation complète requise ni une liste de tous les objets d’un propriétaire. Ajouter une récupération API authentifiée pour les statistiques et les objets possédés. Les demandes anonymes suivent la convention existante : 401. |
| Autorisation (qui a le droit de quoi) | Déduire l’identité de `CurrentUser`/JWT côté backend. Ne pas accepter d’identifiant utilisateur fourni par le navigateur pour sélectionner les données. |
| Frontend (écrans, formulaires) | Ajouter cinq cartes et la liste des objets au tableau de bord, avant les rappels. Afficher l’état de disponibilité et un lien vers chaque fiche. Conserver le traitement global existant des erreurs API. |
| Prérequis absents de l'existant | Il n’existe pas actuellement d’endpoint listant l’ensemble des objets du propriétaire ni d’endpoint fournissant tous les compteurs agrégés. Les routes de réservations existantes sont paginées ou limitées aux rappels pertinents. |

Les données utilisées sont déjà présentes dans les modèles [`Reservation`](../../../backend/app/models/reservation.py) et [`Item`](../../../backend/app/models/item.py). La suppression d’un objet supprime ses réservations liées ; les statistiques représentent donc les données encore présentes en base.

### 6.2. Risques

- **Sécurité** : l’agrégation doit être filtrée côté backend à partir de l’utilisateur authentifié et ne jamais exposer les données d’un autre compte.
- **Interprétation des statuts** : une réservation échue peut rester `active` tant que le prêteur ne l’a pas clôturée ; elle reste donc dans le compteur des actifs.
- **Historique** : aucune statistique ne peut être conservée après suppression des données associées, car les réservations liées à un objet supprimé sont supprimées en cascade.
- **Données financières** : le tarif journalier d’un objet ne prouve pas qu’un paiement a eu lieu ; il ne permet pas de calculer des revenus réels.
- **Erreur de récupération** : un échec API ne doit pas produire des cartes à zéro, qui seraient interprétées à tort comme des résultats valides.

### 6.3. Taille estimée

**M** — la fonctionnalité nécessite des agrégations backend couvrant les deux rôles, une liste sécurisée des objets possédés, leur intégration au client API et de nouveaux éléments sur le dashboard. Aucun changement de schéma ni migration n’est attendu.

## 7. Options et compromis

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Quels indicateurs d’activité ? | Quatre indicateurs séparés par rôle et statut | Totaux globaux de prêts et d’emprunts | A, pour distinguer l’activité de prêteur de celle d’emprunteur |
| Quels statuts comptabiliser ? | Actives et terminées séparément ; annulations exclues | Inclure les annulations dans un total | A, les annulations ne correspondent pas à une activité réalisée |
| Que signifie « actif » ? | Statut stocké `active`, quelle que soit la date | Déduire l’activité à partir des dates | A, cohérent avec les transitions d’état existantes |
| Que compter pour les objets possédés ? | Tous les objets de l’utilisateur | Objets disponibles seulement | A, le total représente l’inventaire complet |
| Quel format de présentation ? | Cartes cumulées sans graphique | Graphique mensuel | A, le MVP ne prévoit pas de série temporelle |
| Que montrer sans activité ? | Indicateurs à zéro et message de liste vide | Masquer les cartes et la liste | A, le tableau de bord reste compréhensible dès la première utilisation |
| Faut-il conserver les historiques supprimés ? | Compter les données encore présentes | Conserver les comptes après suppression | A, conformément aux données et suppressions existantes |
| Où placer les nouvelles sections ? | Cartes, objets, puis rappels | Remplacer ou déplacer les rappels | A, les rappels existants sont conservés |

## 8. MVP et itérations suivantes

- **MVP** : cinq cartes cumulées (emprunts actifs/terminés, prêts actifs/terminés, objets possédés), liste de tous les objets de l’utilisateur avec disponibilité et lien vers leur fiche, état vide, récupération sécurisée et erreurs traitées selon le comportement existant.
- **V2** : réputation et avis, si le besoin est confirmé.
- **Plus tard / backlog** : graphiques ou statistiques mensuelles, conservation de l’historique après suppression, indicateurs financiers basés sur un système de paiement.

## 9. Questions ouvertes

- Aucune question fonctionnelle ouverte à ce stade.