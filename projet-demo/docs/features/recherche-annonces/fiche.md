# Fiche feature — Recherche d’annonces

**Statut** : brouillon  
**Auteurs** : Camille-Fahy  
**Date** : 2026-12-19

## 1. Le problème

Les utilisateurs doivent parcourir la liste des annonces pour retrouver un objet précis. Quand le
catalogue grandit, cela rend la recherche d’un objet plus longue et moins pratique.

Le besoin est exprimé par la demande de pouvoir retrouver des annonces à partir de leur titre.
Aucune mesure d’usage ou enquête quantifiée n’est connue à ce stade.

## 2. L’hypothèse et la métrique

> Si les utilisateurs peuvent rechercher une chaîne présente dans le titre d’une annonce, alors ils
> retrouveront plus facilement les objets qui les intéressent.

- **Métrique** : part des recherches qui mènent à l’ouverture d’une annonce depuis les résultats.
  Le projet ne semble pas disposer d’un suivi analytique des recherches ou des clics.
  L’instrumentation nécessaire est hors MVP et pourra être envisagée comme une évolution future.

## 3. Les utilisateurs concernés

- **Visiteur non connecté** : rechercher une annonce et consulter les résultats, comme il peut déjà
  parcourir le catalogue public.
- **Utilisateur connecté** : rechercher une annonce et consulter les résultats avec les mêmes
  règles de visibilité que les visiteurs.

## 4. User stories et critères d’acceptation

### US-01 — Rechercher une annonce par son titre

En tant que visiteur ou utilisateur connecté, je veux rechercher une annonce à partir d’une partie
de son titre afin de retrouver rapidement l’objet qui m’intéresse.

```text
AC-01.1  Given un catalogue contenant les titres « trotinette-bob » et « Vélo »
         When  l'utilisateur recherche « trotinette »
         Then  les annonces dont le titre contient « trotinette » sont affichées,
               y compris « trotinette-bob », et « Vélo » ne l'est pas

AC-01.2  Given une annonce dont le titre contient « Trotinette »
         When  l'utilisateur recherche « trotinette » ou « TROTINETTE »
         Then  l'annonce est trouvée dans les deux cas, sans distinction de casse

AC-01.3  Given une annonce dont seul le texte de description contient le terme recherché
         When  l'utilisateur effectue cette recherche
         Then  l'annonce n'est pas trouvée sur la base de sa description

AC-01.4  Given un catalogue contenant des annonces
         When  l'utilisateur ne saisit rien ou saisit uniquement des espaces
         Then  la recherche est considérée comme vide et les annonces sont proposées sans filtre

AC-01.5  Given des annonces dont les titres contiennent « 100% » et « 100X »
         When  l'utilisateur recherche « 100% »
         Then  seules les annonces dont le titre contient littéralement « 100% » correspondent
               et « 100X » ne correspond pas

AC-01.6  Given des annonces dont les titres contiennent « Multi_outil » et « MultiXoutil »
         When  l'utilisateur recherche « Multi_ »
         Then  seules les annonces dont le titre contient littéralement « Multi_ » correspondent
               et « MultiX » ne correspond pas

AC-01.7  Given le catalogue public actuellement visible sans connexion
         When  un visiteur ou un utilisateur connecté recherche ou parcourt les annonces
         Then  la recherche conserve la visibilité publique existante, n'expose aucune annonce
               supplémentaire et ne requiert pas une authentification nouvelle
```

### US-02 — Parcourir les résultats paginés

En tant que visiteur ou utilisateur connecté, je veux parcourir les résultats par pages afin
d’accéder à toutes les annonces correspondant à ma recherche ou au catalogue complet.

```text
AC-02.1  Given plus de résultats qu'une page ne peut en présenter, ou un catalogue complet de
         cette taille en l'absence de recherche
         When  l'utilisateur parcourt les pages de résultats
         Then  il peut atteindre chaque annonce correspondante ou chaque annonce du catalogue,
               sans en perdre ni en répéter

AC-02.2  Given que l'utilisateur consulte la première page ou la dernière page de résultats
         When  aucune page précédente ou suivante n'existe dans cette direction
         Then  la navigation n'offre pas de lien vers une page inexistante

AC-02.3 Given que l'utilisateur consulte la dernière page
        When il demande à accéder à une page suivante inexistante
        Then aucune annonce supplémentaire n'est affichée
             et la navigation reste cohérente
```

### US-03 — Comprendre l’absence de résultats

En tant que visiteur ou utilisateur connecté, je veux distinguer une recherche sans correspondance
d’un catalogue vide afin de comprendre pourquoi aucune annonce n’est affichée.

```text
AC-03.1  Given un catalogue contenant des annonces mais aucune dont le titre correspond à la recherche
         When  l'utilisateur soumet cette recherche
         Then  un message indique explicitement qu'aucune annonce ne correspond à sa recherche

AC-03.2  Given un catalogue ne contenant aucune annonce et aucune recherche active
         When  l'utilisateur consulte la liste
         Then  un message indique explicitement qu'aucune annonce n'est disponible
```

## 5. Hors périmètre

- Recherche dans les descriptions.
- Filtres avancés, notamment par disponibilité ou tarif.
- Tri des résultats.
- Recherche sur d’autres champs que le titre.
- Modification des règles d’accès ou de visibilité du catalogue.

## 6. Évaluation technique

### 6.1. Impacts par couche

| Couche | Impact |
|---|---|
| Base de données (tables, contraintes, migration) | Aucun changement de schéma ni migration attendu. |
| Modèle métier (règles, où elles sont vérifiées) | Les résultats doivent correspondre à une recherche de sous-chaîne dans `titre`, sans distinction de casse. Une recherche composée uniquement d’espaces est vide ; `%` et `_` sont des caractères littéraux, pas des jokers. |
| API (routes, codes de statut) | Réutiliser `GET /items` et son paramètre `q`. Le dépôt dispose déjà d’une recherche de sous-chaîne insensible à la casse, mais celle-ci porte actuellement sur le titre **et** la description. Le résultat doit être limité au titre. `skip` et `limit` existent, mais la réponse est une simple liste sans total ni indicateur de page suivante. La pagination utilisera une lecture anticipée d’un résultat supplémentaire pour détecter la page suivante, sans calculer le total. Préserver la visibilité publique existante. |
| Autorisation (qui a le droit de quoi) | La liste actuelle n’exige pas de connexion. Conserver cette règle et ne pas restreindre ou élargir les annonces visibles. |
| Frontend (écrans, formulaires) | Ajouter un champ de recherche et sa soumission sur la page de liste, transmettre le terme à l’API, afficher les états distincts d’absence de résultats et exposer une pagination. Le client API envoie actuellement seulement `limit`; la page frontend ne fournit ni formulaire de recherche ni navigation paginée. |
| Prérequis absents de l'existant | Le backend doit normaliser une recherche vide ou composée uniquement d’espaces et traiter `%` et `_` comme du texte littéral. Le client et la page doivent transmettre le terme et l’offset de page. La page affiche 20 résultats et utilise un résultat supplémentaire, obtenu par lecture anticipée, pour savoir s’il existe une page suivante. Aucun total exact n’est requis ni actuellement renvoyé. Aucun changement de schéma n’est identifié. |

Composants repérés dans l’existant :

- Backend : `backend/app/routers/items.py`, `backend/app/services/item.py`,
  `backend/app/repositories/item.py`.
- Frontend : `frontend/app/api_client.py`, `frontend/app/routers/items.py`,
  `frontend/app/templates/items/list.html`.
- Tests à compléter : `backend/tests/test_item.py`; tests frontend dédiés non repérés.

### 6.2. Risques

- **Sécurité** : l’endpoint de liste est public aujourd’hui. La recherche doit appliquer exactement
  la visibilité actuelle, sans révéler d’annonces supplémentaires.
- **Données existantes** : aucun changement de données attendu.
- **Performance** : le dépôt limite les résultats paginés à 100 par requête et le frontend en
  demande 20. La pagination permet de rendre accessible un catalogue plus grand sans tout charger
  d’un coup. Le contrat actuel ne signale pas de page suivante ; la lecture anticipée d’un résultat
  supplémentaire permettra de le déterminer sans requête de comptage, mais n’exposera pas de total
  exact. La recherche par sous-chaîne utilise `ILIKE` avec des jokers SQL ; `%` et `_` doivent être
  échappés pour ne pas élargir les résultats.

### 6.3. Taille estimée

**S à M** — la recherche de titre existe déjà en partie côté backend et aucune migration n’est
nécessaire. Il reste à relier le frontend, à limiter `q` au titre, à traiter les espaces et les
jokers littéralement, à exposer l’information nécessaire à la pagination et à ajouter les états de
résultats.

## 7. Options et compromis

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Correspondance du titre | Égalité exacte | Le titre contient le terme | **Le titre contient le terme** — demandé; par exemple, « trotinette » trouve « trotinette-bob ». |
| Sensibilité à la casse | Sensible à la casse | Insensible à la casse | **Insensible à la casse** — demandé. |
| Champs recherchés | Titre seulement | Titre et description | **Titre seulement** — la recherche dans les descriptions est hors MVP. |
| Recherche vide | Aucun résultat | Toutes les annonces | **Toutes les annonces** — demandé, y compris au-delà des 20 résultats actuels. |
| Accès au catalogue | Utilisateurs connectés uniquement | Visiteurs et utilisateurs connectés | **Conserver l’accès existant** — le catalogue actuel est public. |
| Présentation d’un catalogue supérieur à 20 résultats | Limiter aux 20 premiers | Pagination pour rendre tous les résultats accessibles | **Pagination avec lecture anticipée d’un résultat supplémentaire** — toutes les annonces restent accessibles et l’existence d’une page suivante est déterminée sans calculer de total. |
| Caractères `%` et `_` dans la recherche | Jokers | Texte littéral | **Texte littéral** — ces caractères ne doivent pas élargir les correspondances. |

## 8. MVP et itérations suivantes

- **MVP** : US-01, US-02 et US-03 ; recherche de sous-chaîne dans le titre, insensible à la casse,
  recherche vide ou composée uniquement d’espaces, caractères `%` et `_` littéraux, pagination du
  catalogue public, et messages explicites pour les résultats absents et le catalogue vide.
- **V2** : aucune évolution définie à ce stade.
- **Plus tard / backlog** : instrumentation de la métrique proposée, hors MVP.

## 9. Questions ouvertes

- Aucune question ouverte à ce stade.

