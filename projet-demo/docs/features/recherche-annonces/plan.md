# Plan d’implémentation — Recherche d’annonces

**Fiche :** `docs/features/recherche-annonces/fiche.md`  
**Statut :** Validé  
**Périmètre :** MVP — US-01, US-02 et US-03  
**Date :** 2026-12-19

## 1. Rappel du périmètre

Le MVP porte exclusivement sur :
- La recherche partielle et insensible à la casse dans le titre des annonces.
- La consultation du catalogue public.
- La pagination des résultats.
- La distinction entre les différents états d'absence de résultats.

Sont hors périmètre : recherche dans la description, filtres avancés, tri supplémentaire, modification des règles de visibilité et instrumentation analytique.

## 2. Décisions retenues

- **Pas de migration :** la recherche et les paramètres `q`, `skip` et `limit` existent déjà côté API. Le modèle de données n'a pas à changer.
- **API :** réutiliser `GET /items` et sa réponse actuelle sous forme de liste.
- **Recherche :** filtrer uniquement sur `Item.titre`, avec une recherche partielle et insensible à la casse.
- **Normalisation :** supprimer les espaces de bord de `q`. Une valeur vide après normalisation signifie « aucune recherche ». Les espaces internes restent significatifs.
- **Caractères spéciaux :** échapper `%`, `_` et le caractère d'échappement SQL dans le motif `ILIKE`. Le caractère d'échappement utilisé doit être explicite et cohérent avec la clause SQL `ESCAPE`.
- **Pagination :** conserver le tri stable par `Item.id` et la pagination par offset déjà appliqués par le dépôt.
- **Frontend :** afficher 20 annonces par page et demander 21 résultats. Le résultat supplémentaire sert uniquement à déterminer s'il existe une page suivante. Aucun total n'est nécessaire.
- **Page hors plage :** afficher une page vide avec un message distinct et un lien de retour à la première page, en conservant le terme recherché.
- **Visibilité :** conserver le caractère public de `GET /items`, sans modifier les dépendances d'authentification ni les règles de visibilité actuelles.

Les étapes frontend dépendent du contrat de recherche et de pagination existant côté API. La normalisation des espaces de bord et le comportement d'une page demandée hors plage sont des choix techniques retenus pour ce MVP.

## 3. Étapes d'implémentation

### Étape 1 — Limiter et fiabiliser la recherche backend

**Objectif :** faire correspondre le comportement de l'API au contrat de recherche du MVP, sans changer son format de réponse.

**Fichiers concernés :**
- `backend/app/services/item.py`
- `backend/app/repositories/item.py`
- `backend/tests/test_item.py`

**Changements :**
- Normaliser `search` dans le service : retirer les espaces de bord et transmettre `None` si la chaîne est vide.
- Dans le dépôt, ne filtrer que sur `Item.titre`.
- Conserver la recherche partielle et insensible à la casse.
- Échapper les caractères spéciaux `%`, `_` et le caractère d'échappement SQL.
- Garder le comportement existant pour `skip`, `limit`, `disponible` et le tri par identifiant.
- Ne modifier ni le routeur API, qui accepte déjà `q`, ni le schéma de base de données.

**Tests à écrire dans `backend/tests/test_item.py` :**
- `test_ac_01_1_recherche_partielle_dans_le_titre` : « trotinette » trouve « trotinette-bob » mais pas « Vélo ».
- `test_ac_01_2_recherche_insensible_a_la_casse` : les variantes `trotinette` et `TROTINETTE` trouvent le même titre.
- `test_ac_01_3_recherche_ignore_la_description` : une correspondance dans la description seule ne retourne pas l'annonce.
- `test_ac_01_4_recherche_vide_ou_espaces_retourne_tout` : chaîne absente, vide et composée d'espaces.
- `test_ac_01_5_pourcent_recherche_litterale` : `100%` trouve un titre contenant `100%`, pas `100X`.
- `test_ac_01_6_underscore_recherche_litterale` : `Multi_` trouve `Multi_outil`, pas `MultiXoutil`.
- `test_caractere_echappement_recherche_litterale` : le caractère d'échappement SQL est lui-même recherché littéralement.
- `test_ac_01_7_recherche_publique_identique_anonyme_connecte` : comparer les annonces retournées à un visiteur et à un utilisateur connecté.

**Critères couverts :** AC-01.1 à AC-01.7.

**Vérification :** depuis la racine du dépôt, après démarrage des services :

```bash
docker compose exec backend pytest -q tests/test_item.py
```

### Étape 2 — Ajouter la recherche et distinguer les états vides dans le frontend

**Objectif :** permettre de soumettre une recherche depuis la liste publique et d'en comprendre le résultat.

**Fichiers concernés :**
- `frontend/app/api_client.py`
- `frontend/app/routers/items.py`
- `frontend/app/templates/items/list.html`

**Changements :**
- Faire accepter à `ApiClient.list_items` le terme de recherche et transmettre `q` à `GET /items`.
- Ajouter un formulaire GET sur `/items`.
- Ne pas exposer de filtre de disponibilité ou autre filtre avancé.
- Représenter la recherche soumise dans le champ et conserver le terme lors de l'affichage.
- Distinguer une liste vide sans recherche (« aucune annonce disponible ») d'une recherche active sans résultat (« aucune annonce ne correspond à votre recherche »).
- Continuer à afficher les annonces et le formulaire aux visiteurs comme aux utilisateurs connectés.

**Vérification concrète :**

1. Démarrer l'application :

```bash
docker compose up --build -d
```

2. Ouvrir `/items` dans un navigateur et soumettre une recherche correspondante puis une recherche sans correspondance.
3. Vérifier les deux états vides séparément :
   - Catalogue de test vide sans recherche.
   - Catalogue non vide avec recherche sans correspondance.
4. Vérifier que `q` reste dans l'URL et dans le champ après soumission.
5. Vérifier le résultat avec un visiteur puis un utilisateur connecté.

**Smoke test :**

```bash
curl -fsS 'http://localhost:8080/items?q=trotinette'
```

**Critères couverts :** présentation de la recherche pour AC-01.1 à AC-01.7 ; AC-03.1 et AC-03.2.

**Dépendance :** étape 1 ; cette étape utilise le contrat de recherche backend qu'elle valide.

### Étape 3 — Paginer les résultats, recherche comprise

**Objectif :** rendre accessibles toutes les annonces correspondantes sans perte ni répétition et sans lien vers une page suivante inexistante.

**Fichiers concernés :**
- `frontend/app/api_client.py`
- `frontend/app/routers/items.py`
- `frontend/app/templates/items/list.html`
- `backend/tests/test_item.py`

**Changements :**
- Ajouter un paramètre de page à la route frontend et le traduire en `skip=(page - 1) * 20`.
- Transmettre également `q` à l'API.
- Demander `limit=21`, afficher au plus 20 annonces et utiliser la 21e uniquement pour déterminer `has_next`.
- Ajouter les liens « précédente » et « suivante » uniquement quand ils sont valides.
- Conserver `q` lors de la navigation.
- Sur une page au-delà des résultats disponibles, ne rien afficher de supplémentaire ; montrer un état de page vide distinct et un lien vers la première page en conservant `q`.
- Ne pas calculer ni exposer de total.
- Ne pas modifier l'ordre stable ni les limites API actuelles.

**Tests backend à écrire dans `backend/tests/test_item.py` :**
- `test_ac_02_1_parcours_pages_sans_perte_ni_doublon` : parcourir les résultats avec les offsets successifs ; vérifier que toutes les annonces attendues sont accessibles et que les annonces retournées ne présentent ni omission ni répétition. Répéter sans recherche.
- `test_ac_02_3_offset_hors_plage_retourne_aucun_resultat` : un offset au-delà du dernier résultat ne retourne aucune annonce supplémentaire.

**Vérification concrète :**

1. Exécuter les tests backend :

```bash
docker compose exec backend pytest -q tests/test_item.py
```

2. Avec plus de 20 annonces, ouvrir la première puis la dernière page dans le navigateur.
3. Vérifier le nombre d'annonces visibles, les identifiants, le maintien de la recherche et l'absence du lien « précédente » sur la première page et « suivante » sur la dernière.
4. Demander une page hors plage, vérifier l'absence d'annonce et le retour possible à la première page.
5. Vérifier que le lien de retour conserve le terme recherché.

**Smoke tests :**

```bash
curl -fsS 'http://localhost:8080/items?page=1'
curl -fsS 'http://localhost:8080/items?page=2&q=trotinette'
```

**Critères couverts :** AC-02.1 à AC-02.3.

**Dépendance :** étape 2, afin que la pagination s'intègre au formulaire et aux états de recherche déjà en place.

## 4. Traçabilité critères → tests

| Critère | Test ou vérification | Étape |
|---|---|---|
| AC-01.1 | `test_ac_01_1_recherche_partielle_dans_le_titre` | 1 |
| AC-01.2 | `test_ac_01_2_recherche_insensible_a_la_casse` | 1 |
| AC-01.3 | `test_ac_01_3_recherche_ignore_la_description` | 1 |
| AC-01.4 | `test_ac_01_4_recherche_vide_ou_espaces_retourne_tout` | 1 |
| AC-01.5 | `test_ac_01_5_pourcent_recherche_litterale` | 1 |
| AC-01.6 | `test_ac_01_6_underscore_recherche_litterale` | 1 |
| AC-01.7 | `test_ac_01_7_recherche_publique_identique_anonyme_connecte` et recette navigateur anonyme/connectée | 1–2 |
| AC-02.1 | `test_ac_02_1_parcours_pages_sans_perte_ni_doublon` et recette navigateur catalogue complet/recherche | 3 |
| AC-02.2 | Recette navigateur : absence des liens précédente/suivante aux limites | 3 |
| AC-02.3 | `test_ac_02_3_offset_hors_plage_retourne_aucun_resultat` et recette navigateur page hors plage | 3 |
| AC-03.1 | Vérification navigateur d'une recherche sans correspondance ; vérifier le message distinct | 2 |
| AC-03.2 | Vérification navigateur d'un catalogue vide sans recherche ; vérifier le message distinct | 2 |

Le test supplémentaire `test_caractere_echappement_recherche_litterale` vérifie la robustesse de l'échappement SQL.

## 5. Migration et retour arrière

Aucune migration n'est prévue : la fonctionnalité ne modifie ni tables ni contraintes.

Il n'y a pas de données à transformer ni de downgrade Alembic à préparer.

En cas de retour arrière, retirer les changements applicatifs des étapes livrées ; le schéma de données demeure inchangé.

## 6. Recette manuelle

1. Préparer un catalogue de plus de 20 annonces, dont les titres incluent `trotinette-bob`, `Vélo`, `Trotinette`, `100%`, `100X`, `Multi_outil` et `MultiXoutil`. Ajouter une annonce dont seule la description contient le terme recherché.
2. En visiteur, puis connecté, ouvrir `/items` et comparer les annonces visibles : aucune connexion nouvelle ne doit être exigée et aucune annonce supplémentaire ne doit apparaître.
3. Rechercher `trotinette`, `TROTINETTE` et une valeur entourée d'espaces ; vérifier les correspondances partielles et insensibles à la casse.
4. Rechercher une chaîne vide puis uniquement des espaces ; vérifier que le catalogue est affiché sans filtre.
5. Rechercher `100%` puis `Multi_` ; vérifier que `%` et `_` ne sont pas interprétés comme des jokers SQL.
6. Rechercher le caractère d'échappement SQL utilisé ; vérifier qu'il est lui aussi traité littéralement.
7. Rechercher un terme présent uniquement dans une description ; vérifier que l'annonce ne ressort pas.
8. Parcourir toutes les pages du catalogue, puis celles d'une recherche ; vérifier que les annonces accessibles ne sont ni perdues ni répétées, que le terme est conservé et que les contrôles de navigation sont cohérents.
9. Dans un catalogue non vide, effectuer une recherche sans correspondance et vérifier le message associé. Dans un catalogue vide sans recherche, vérifier le message de catalogue vide.
10. Demander manuellement une page hors plage ; vérifier qu'aucune annonce n'est affichée et que le lien de retour à la première page conserve la recherche.

## 7. Limites de validation

Le frontend ne dispose actuellement pas de suite de tests dédiée. La validation de l'interface est donc prévue sous forme de recette navigateur, en complément des tests backend.

La validation finale devra comprendre l'exécution des tests backend, la recette manuelle et la vérification des critères de la fiche.

---

**Statut final :** à passer à `Validé` après relecture et vérification de toutes les étapes.