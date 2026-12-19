# Preuves de validation — Recherche d’annonces

## Tests automatisés

Les résultats ci-dessous proviennent des sorties locales fournies par l’utilisateur. Ils ne sont
pas présentés comme des exécutions réalisées par l’auteur de cette documentation.

### Frontend

Commande exécutée depuis `frontend/` :

```bash
python -m pytest -q
```

```text
6 passed, 63 warnings in 0.13s
```

Les avertissements rapportés concernent des dépréciations de dépendances, notamment
`BlockingPortal` et `asyncio.iscoroutinefunction`.

### Backend

Commande exécutée depuis la racine du projet :

```bash
docker compose exec backend pytest -q
```

```text
97 passed, 2 warnings in 25.37s
```

Cette exécution couvre la suite backend complète, dont les tests de recherche et de pagination de
[`backend/tests/test_item.py`](../../../../backend/tests/test_item.py). Les deux avertissements
rapportés concernent l’import `python_multipart` et l’alias `BlockingPortal`.

## Recette manuelle sur localhost

L’utilisateur indique avoir exécuté l’ensemble des vérifications ci-dessous sur `localhost` et
avoir observé un comportement conforme aux attentes. Les résultats rapportés sont résumés par
scénario; aucune mesure, capture d’écran ou donnée de test précise n’est ajoutée.

| Groupe | Objectif et vérifications réalisées | Résultat observé |
|---|---|---|
| Recherche (AC-01) | Vérifier une recherche partielle dans le titre, sans distinction de casse; une recherche vide ou composée d’espaces; l’exclusion d’une annonce dont seul le texte de description contient le terme; le traitement littéral de `%`, `_` et du caractère d’échappement SQL; et le message sans résultat. | Conforme aux attentes selon la validation manuelle communiquée. |
| Pagination (AC-02) | Dans un catalogue de plus de 20 annonces, vérifier la répartition des annonces, les liens suivant/précédent, le maintien de `q` dans les URL, l’absence de « Précédente » sur la première page et de « Suivante » sur la dernière. Accéder aussi à une page hors plage et vérifier son message ainsi que le retour à la première page avec `q` conservé. | Conforme aux attentes selon la validation manuelle communiquée. |
| États vides (AC-03) | Vérifier séparément le message d’un catalogue entièrement vide et celui d’une recherche sans correspondance, puis confirmer que les deux situations sont distinguées. | Conforme aux attentes selon la validation manuelle communiquée. |
| Accès public | Effectuer une recherche sans authentification puis avec un utilisateur connecté et vérifier que les résultats restent accessibles dans les deux cas. | Conforme aux attentes selon la validation manuelle communiquée. |

### Rejouer la recette

Sur l’application lancée localement, reprendre les scénarios du tableau dans la page de catalogue
(`/items`). Pour les cas de pagination, disposer d’un catalogue contenant plus de 20 annonces;
pour les états vides, vérifier séparément un catalogue vide et une recherche sans correspondance.
Les recherches avec `%`, `_` et le caractère d’échappement nécessitent des titres contenant les
caractères concernés. Comparer les résultats et les contrôles de navigation à ceux décrits dans la
[fiche fonctionnelle](../fiche.md) et le [plan d’implémentation](../plan.md).

## Portée

Les tests automatisés backend et frontend, et la recette manuelle localhost, sont des validations
distinctes. Les résultats d’exécution automatisée sont repris des logs fournis par l’utilisateur;
la conformité de la recette manuelle est son observation rapportée. Aucun résultat n’a été
recalculé ou mesuré pendant la rédaction.
