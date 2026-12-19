# 04 — Revue et corrections

## Métadonnées

- **Source :** fichier de prompts retrouvé dans ce dossier; date et session non indiquées.
- **Objectifs :** demander une revue de la branche, puis renforcer le frontend avec un correctif de
  pagination hors limites et des tests de régression.
- **Limite :** le contenu de ces prompts n’établit pas à lui seul que les changements demandés ont
  été effectués ni que les tests ont été exécutés.

## Prompts retrouvés

### Prompt 1 — Relecture de la branche

````text
relis la branche feature/recherche-annoncesPour chaque défaut remonté, décidez : corriger, ou écarter avec une raison
````

### Prompt 2 — Tests de régression frontend

````text
Tests de régression frontend pour la recherche d'annonces

## Contexte
Nous travaillons sur la branche `feature/recherche-annonces` du projet GearShare.

La fonctionnalité de recherche et de pagination est implémentée et les tests backend passent actuellement.

Une revue de code a cependant identifié un manque : les comportements du frontend ne sont pas protégés par des tests automatisés.

Le frontend utilise :

- FastAPI ;
- Jinja2 ;
- `httpx` ;
- Python 3.12.
Il n'existe actuellement aucun dossier de tests frontend.

## Objectifs

### 1. Corriger la pagination hors limites
Dans `frontend/app/routers/items.py`, la fonction `list_items_page` définit actuellement :

```
"has_previous": page > 1,
"previous_url": page_url(page - 1) if page > 1 else None,
```
Problème : lorsqu'un utilisateur demande une page inexistante, par exemple `/items?page=10`, un lien « Précédente » vers la page 9 est affiché alors que cette page peut également être inexistante.

Corriger ce comportement :

- une page hors limites ne doit pas afficher de lien « Précédente » ;
- le lien « Retour à la première page » doit rester disponible ;
- conserver le paramètre de recherche `q` dans ce lien.

### 2. Créer une suite de tests frontend
Créer un dossier `frontend/tests/` et des tests automatisés avec `pytest` et `fastapi.testclient.TestClient`.

Les tests doivent utiliser le mécanisme de dépendance ou le monkeypatch pour simuler `api_client.list_items`.

Ne pas appeler réellement le backend ni la base de données.

Tester au minimum les scénarios suivants :

**A. Catalogue vide**

- GET `/items`
- L'API simulée retourne `[]`.
- Vérifier que le message « Aucune annonce disponible pour le moment. » apparaît.
- Vérifier que le message de recherche sans résultat n'apparaît pas.
**B. Recherche sans résultat**

- GET `/items?q=vélo`
- L'API simulée retourne `[]`.
- Vérifier que le message « Aucune annonce ne correspond à votre recherche. » apparaît.
- Vérifier que le message du catalogue vide n'apparaît pas.
**C. Page hors limites**

- GET `/items?page=3`
- L'API simulée retourne `[]`.
- Vérifier que le message « Cette page ne contient aucune annonce. » apparaît.
- Vérifier que le lien « Retour à la première page » est présent et pointe vers `/items?page=1`.
- Vérifier que le lien « Précédente » n'est pas affiché.
**D. Page hors limites avec recherche**

- GET `/items?q=vélo&page=3`
- L'API simulée retourne `[]`.
- Vérifier que le lien de retour à la première page conserve le paramètre `q`.
- Vérifier que le lien « Précédente » n'est pas affiché.
**E. Pagination normale**

- Vérifier qu'une page intermédiaire affiche les liens « Précédente » et « Suivante » lorsque les données simulées le justifient.
- Vérifier que les URLs conservent le paramètre `q`.
- Vérifier qu'une première page n'affiche pas de lien « Précédente ».

### 3. Vérifier la configuration des tests
Consulter `frontend/requirements.txt` et `frontend/Dockerfile`.

Ajouter uniquement les dépendances de test nécessaires, sans modifier inutilement les dépendances de production.

Si `pytest` doit être ajouté, privilégier une dépendance de développement ou une installation adaptée à l'environnement de test.

Documenter la commande permettant d'exécuter les tests frontend.

## Contraintes importantes

- Ne pas modifier le contrat de l'API backend.
- Ne pas modifier les migrations Alembic.
- Ne pas modifier les tests backend existants.
- Ne pas modifier la logique de recherche SQL.
- Ne pas modifier la pagination par lots de 20 annonces avec récupération de 21 résultats.
- Ne pas modifier les deux stashes existants concernant la fonctionnalité des avis.
- Ne pas ajouter de fonctionnalités supplémentaires.
- Respecter l'architecture actuelle du projet.
````
