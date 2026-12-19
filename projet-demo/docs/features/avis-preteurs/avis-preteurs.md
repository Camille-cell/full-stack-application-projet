
# Fiche feature — Avis et réputation des prêteurs

**Statut** : validée
**Auteurs** : Camille Fahy
**Date** : 2026-12-18

## 1. Le problème

Les emprunteurs manquent de repères pour évaluer un prêteur qu’ils ne connaissent pas. Ils ne savent pas à quoi s’attendre de l’expérience de prêt et peuvent renoncer à emprunter du matériel coûteux ou chercher ailleurs.

Le signal initial est une enquête où six utilisateurs sur dix disent hésiter à emprunter du matériel à une personne inconnue. Plusieurs prêteurs regrettent également de ne pas pouvoir se faire une réputation.

## 2. L’hypothèse et la métrique

> Si les emprunteurs peuvent consulter les avis identifiables laissés par d’autres emprunteurs sur les prêteurs, alors ils auront davantage confiance et davantage de prêts seront réalisés.

- **Métrique** : nombre de prêts clôturés pendant les six mois suivant le lancement, comparé aux six mois précédents. La date réelle de clôture est enregistrée dans `terminee_at`; aucune date passée ne sera déduite de `date_fin`. Sans source historique fiable, la période précédant le lancement ne pourra pas être comparée et la mesure débutera à la mise en place de cet horodatage.

## 3. Les utilisateurs concernés

- **Emprunteur — utilisateur prioritaire** : consulter la réputation d’un prêteur avant d’emprunter, puis témoigner de son expérience après un prêt terminé.
- **Propriétaire du matériel / prêteur** : clôturer une réservation active après avoir récupéré son objet. Sa réputation est évaluée par les emprunteurs précédents.

## 4. User stories et critères d’acceptation

### US-01 — Clôturer un prêt

En tant que propriétaire du matériel, je veux clôturer une réservation active après avoir récupéré mon objet afin que le prêt soit marqué comme terminé et que l’emprunteur puisse laisser un avis.

```text
AC-01.1  Given une réservation existante au statut active et son propriétaire connecté
         When  le propriétaire clôture la réservation
         Then  la réservation passe au statut terminee

AC-01.2  Given une réservation existante au statut active et un utilisateur non connecté
         When  cet utilisateur tente de la clôturer
         Then  l'action est refusée avec le statut 401

AC-01.3  Given une réservation existante au statut active et un utilisateur qui n'est pas
         le propriétaire du matériel
         When  cet utilisateur tente de la clôturer
         Then  l'action est refusée avec le statut 403

AC-01.4  Given une réservation qui n'existe pas
         When  un utilisateur tente de la clôturer
         Then  la ressource est signalée comme introuvable avec le statut 404

AC-01.5  Given une réservation qui n'est pas au statut active
         When  le propriétaire tente de la clôturer
         Then  l'action est refusée comme conflit d'état avec le statut 409
```

### US-02 — Déposer un avis sur un prêteur

En tant qu’emprunteur, je veux laisser rapidement une note et, si je le souhaite, un commentaire sur le prêteur après un prêt terminé afin de témoigner de mon expérience.

```text
AC-02.1  Given une réservation existante au statut terminee et son emprunteur connecté
         When  l'emprunteur soumet une note entière de 1 à 5 et, éventuellement,
               un commentaire de 50 mots maximum
         Then  un avis est enregistré et associé au prêteur de cette réservation
               et à l'emprunteur qui l'a soumis

AC-02.2  Given une réservation terminée avec du matériel rendu abîmé ou un désaccord
         When  l'emprunteur associé soumet un avis valide
         Then  l'avis peut être enregistré

AC-02.3  Given une réservation annulée ou qui n'est pas terminée
         When  un utilisateur tente de donner un avis
         Then  l'avis est refusé comme conflit d'état avec le statut 409

AC-02.4  Given un utilisateur qui n'est pas l'emprunteur de la réservation
         When  il tente de donner un avis
         Then  l'action est refusée avec le statut 403

AC-02.5  Given une réservation qui n'existe pas
         When  un utilisateur tente de lui associer un avis
         Then  la ressource est signalée comme introuvable avec le statut 404

AC-02.6  Given une réservation qui possède déjà un avis
         When  son emprunteur tente d'en soumettre un second
         Then  le doublon est refusé avec le statut 409

AC-02.7  Given une note qui n'est pas un entier compris entre 1 et 5
         ou un commentaire de plus de 50 mots
         When  l'emprunteur soumet son avis
         Then  l'entrée est refusée comme invalide avec le statut 422
         Les mots sont les séquences non vides séparées par un ou plusieurs
         caractères d'espacement, après retrait des espaces de début et de fin.
         Un commentaire vide ou composé uniquement d'espaces est absent.

AC-02.8  Given un utilisateur non connecté
         When  il tente de soumettre un avis
         Then  l'action est refusée avec le statut 401

AC-02.9  Given un avis déjà enregistré
         When  son auteur tente de le modifier ou de le supprimer
         Then  aucune modification ni suppression n'est possible

AC-02.10 Given un avis enregistré et la suppression du compte de son auteur,
               du prêteur, de l'objet ou de la réservation associée
         When  la suppression est effectuée
         Then  l'avis reste conservé
```

### US-03 — Consulter la réputation d’un prêteur

En tant qu’utilisateur connecté, je veux consulter les avis laissés par les emprunteurs afin d’évaluer l’expérience passée avec un prêteur.

```text
AC-03.1  Given un objet dont le prêteur a des avis et un utilisateur connecté
         When  l'utilisateur consulte la fiche de l'objet
         Then  il voit les avis sur le prêteur, les commentaires éventuels,
               le nom affiché (`display_name`) de chaque emprunteur, sans adresse mail,
               le nombre d'avis et la note moyenne arrondie à un chiffre après la virgule

AC-03.2  Given un utilisateur non connecté
         When  il tente de consulter les avis
         Then  l'accès est refusé avec le statut 401

AC-03.3  Given un prêteur sans avis
         When  un utilisateur connecté consulte la fiche de son objet
         Then  il voit qu'il n'y a pas encore d'avis
               et aucune note moyenne n'est présentée

AC-03.4  Given un prêteur qui n'existe pas
         When  un utilisateur connecté consulte sa réputation
         Then  la ressource est signalée comme introuvable avec le statut 404
```

## 5. Hors périmètre

- Avis du prêteur sur l’emprunteur.
- Réponse du prêteur aux avis.
- Modification ou suppression d’un avis par son auteur.
- Avis sur une réservation annulée ou non terminée.
- Signalement et modération des avis.
- Consultation des avis par des utilisateurs non connectés.
- Évaluation séparée de critères tels que la ponctualité, l’état du matériel ou la qualité des échanges : l’avis porte globalement sur l’expérience avec le prêteur.

## 6. Évaluation technique

### 6.1. Impacts par couche

| Couche | Impact |
|---|---|
| Base de données (tables, contraintes, migration) | Ajouter la persistance des avis, liés à une réservation et à leur auteur. Garantir au plus un avis par réservation et une note entière de 1 à 5. Une migration additive est à prévoir. Conserver les avis malgré la suppression de leur auteur, du prêteur, de l’objet ou de la réservation. Copier le `display_name` de l’emprunteur dans un snapshot conservé avec l’avis; ne pas copier l’adresse mail. |
| Modèle métier (règles, où elles sont vérifiées) | Ajouter la clôture réservée au propriétaire du matériel pour une réservation active. Vérifier qu’un avis est soumis par l’emprunteur concerné, après une réservation terminée et non annulée. |
| API (routes, codes de statut) | Ajouter la clôture d’une réservation, le dépôt d’un avis et la consultation des avis et agrégats. Codes attendus selon les conventions du projet : 401, 403, 404, 409 et 422. |
| Autorisation (qui a le droit de quoi) | Le propriétaire du matériel clôture la réservation. Seul l’emprunteur associé peut laisser un avis. Seuls les utilisateurs connectés peuvent consulter les avis. Les identités proviennent de l’utilisateur connecté et de la réservation, jamais du corps de la requête. |
| Frontend (écrans, formulaires) | Ajouter la clôture d’une réservation pour son propriétaire, le formulaire d’avis après clôture, et l’affichage des avis et de l’agrégat. Afficher la réputation sur la fiche de l’objet.|
| Prérequis absents de l’existant | Le statut `terminee` existait sans route de clôture ni horodatage réel; l’étape 1 ajoute la clôture et `terminee_at`. L’identité affichée provient du `display_name` existant; aucun nom/prénom séparé ni adresse mail ne sont ajoutés à l’avis. |

### 6.2. Risques

- **Sécurité** : les commentaires sont du contenu fourni par les utilisateurs et doivent être affichés sans exécuter de contenu actif. Les avis sont identifiables. L’absence de signalement et de modération est une limite acceptée du MVP. Le `display_name` est visible par les utilisateurs connectés et son snapshot est conservé après suppression du compte; l’adresse mail n’est ni exposée dans l’avis ni copiée.
- **Données existantes** : la persistance des avis est nouvelle. La conservation des avis doit être garantie même si des suppressions en cascade existent sur les données associées.
- **Performance** : la réputation requiert le calcul d’une moyenne et d’un nombre d’avis. Le comportement des requêtes devra être vérifié si le volume d’avis augmente.

### 6.3. Taille estimée

**M — estimation provisoire** : le MVP traverse la persistance, les règles métier, l’API et le frontend, et ajoute le préalable de clôture des réservations. La modération et les réponses aux avis sont exclues.

## 7. Options et compromis

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Qui peut laisser un avis ? | Emprunteur uniquement | Emprunteur et prêteur | **Emprunteur uniquement** — la priorité est de rassurer les emprunteurs sur les prêteurs. |
| Quand un avis peut-il être laissé ? | Après toute réservation | Après clôture d’un prêt non annulé | **Après clôture seulement** — l’avis porte sur une expérience de prêt effectivement terminée. |
| Qui peut clôturer une réservation ? | Emprunteur ou propriétaire | Propriétaire du matériel uniquement | **Propriétaire uniquement**, et seulement pour une réservation active — décision donnée pour le cadrage. |
| Combien d’avis par réservation ? | Plusieurs | Un seul | **Un seul**, soumis par l’emprunteur — décision donnée pour le cadrage. |
| L’avis peut-il être modifié ou supprimé par son auteur ? | Oui | Non | **Non** — l’avis reste visible sans modification ni suppression. |
| Quel contenu demander ? | Note seule | Note et commentaire obligatoire | **Note entière de 1 à 5 et commentaire facultatif** — le formulaire doit rester simple et rapide. |
| Qui peut consulter les avis ? | Tous les visiteurs | Utilisateurs connectés | **Utilisateurs connectés uniquement**, avec auteur identifiable — décision donnée pour le cadrage. |
| Le prêteur peut-il répondre ? | Oui | Non | **Non** — seuls les avis rédigés par les emprunteurs sont affichés. |
| Prévoir signalement et modération dans le MVP ? | Oui | Non | **Non** — signalement et modération sont hors périmètre pour le moment. |
| Où afficher la réputation ? | Profil prêteur | Fiche de l’objet | **Fiche de l’objet** — décision donnée pour le cadrage.|
| Quelles informations identifieront l’emprunteur ? | Nom et prénom | Nom affiché | **Le `display_name` existant**, conservé dans un snapshot; l’adresse mail n’est pas copiée. |
| Quelle longueur maximale pour le commentaire ? | 50 mots | Autre limite | **50 mots maximum**; chaque séquence non vide séparée par un ou plusieurs caractères d’espacement compte comme un mot, après retrait des espaces de bord. Un commentaire vide ou composé uniquement d’espaces est absent. |
| Comment afficher la moyenne ? | Arrondi à l’unité | Arrondi à un chiffre après la virgule | **Arrondi à un chiffre après la virgule** — décision donnée pour le cadrage. |
| Que deviennent les avis après suppression d’une entité liée ? | Supprimés avec l’entité | Conservés | **Conservés**, même après suppression du compte, du prêteur, de l’objet ou de la réservation; le snapshot `display_name` est gardé. |
| Quelle période utiliser pour mesurer l’évolution ? | Six mois | Autre période | **Six mois après lancement, comparés aux six mois précédents**, si une source historique fiable permet de dater les clôtures passées. |

## 8. MVP et itérations suivantes

- **MVP** : US-01, US-02 et US-03 — clôture d’une réservation active par le propriétaire, avis unique de l’emprunteur après clôture, puis consultation authentifiée des avis et de la réputation.
- **V2** : signalement et modération des avis, si ce besoin est confirmé.
- **Plus tard / backlog** : toute évolution de réputation qui ajouterait d’autres contributeurs ou des critères d’évaluation distincts.

## 9. Questions ouvertes

- Comment garantir techniquement la conservation des avis et des informations d’identité malgré les suppressions d’entités liées ?
- Comment consulter ou présenter les avis conservés si l’objet ou le prêteur n’est plus disponible ?
- Vérifier l’impact sur la vie privée de l’affichage et de la conservation du `display_name`.
- Vérifier la disponibilité des données nécessaires à la comparaison des deux périodes de six mois.
## 10. Checklist de validation de la fiche

- [x] Le problème est centré sur le manque de repères des emprunteurs concernant les prêteurs.
- [x] L’hypothèse et la métrique correspondent à la priorité de confiance des emprunteurs.
- [x] Les trois user stories demandées sont présentes.
- [x] Les critères couvrent les succès, l’authentification, les permissions, les ressources absentes, les doublons et les notes invalides.
- [x] Les règles de clôture, d’éligibilité à un avis et de visibilité reprennent les décisions du cadrage.
- [x] Le hors périmètre demandé est explicite.
- [x] L’absence actuelle de route de clôture est signalée comme prérequis technique.
- [x] Les questions ouvertes ci-dessous sont tranchées.
- [x] La fiche est relue et validée.

