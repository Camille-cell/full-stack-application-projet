# Revue technique — Recherche d’annonces

## Conclusion

Le code observé implémente les choix centraux de la fiche : recherche partielle insensible à la
casse sur le titre, recherche littérale des caractères SQL spéciaux, maintien de l’accès public et
pagination sans comptage total. Le parcours réutilise l’API et les couches backend existantes.

Cette revue compare le code et les tests à la fiche et au plan. Les résultats d’exécution
communiqués localement sont consignés dans les [preuves de validation](../preuves/validation-finale.md);
la recette manuelle localhost y est rapportée par l’utilisateur, sans vérification indépendante
dans cette revue.

## Comparaison entre fiche, plan, code et tests

| Sujet | Attendu | Constat |
|---|---|---|
| Recherche par titre seulement | Fiche et plan : aucune recherche dans la description | Le repository filtre `Item.titre`; un test vérifie qu’un terme présent uniquement dans la description ne retourne pas l’objet. |
| Recherche vide et espaces | Fiche : afficher sans filtre | Le service retire les espaces de bord et transforme une chaîne vide en `None`; le test backend couvre terme absent, chaîne vide, espaces et espaces de bord. |
| `%`, `_` et échappement | Fiche : caractères littéraux | Le repository échappe `\`, `%` et `_`; les trois cas ont des tests backend dédiés. |
| Catalogue public | Fiche : mêmes règles pour visiteur et utilisateur connecté | Le routeur backend reste sans dépendance d’authentification; un test compare les résultats anonymes et authentifiés. |
| Pagination et navigation | Plan : 20 éléments visibles, lecture anticipée d’un élément, conservation de `q` | La route frontend demande 21 éléments, affiche les 20 premiers et construit les liens avec `q`. |
| États vides | Fiche : distinguer recherche sans résultat et catalogue vide | Le template affiche des messages séparés; les tests frontend couvrent les deux branches avec un client API simulé. |
| Page hors limites | Plan : liste vide, état distinct et retour à la première page en conservant `q` | Implémenté dans la route et le template; les tests frontend présents couvrent le retour et le maintien de la recherche. |

## Écarts et limites documentaires

1. **Tests frontend ajoutés après le plan.** Le plan indique qu’aucune suite frontend dédiée n’a été
   repérée et prévoit une recette navigateur. Le commit `77f4686` ajoute `frontend/tests/`,
   `requirements-dev.txt` et `frontend/README.md`, mais le plan n’a pas été actualisé pour refléter
   ces tests.
2. **Statut du plan contradictoire.** Son en-tête indique `Validé`, alors que sa dernière ligne
   annonce un statut à passer à `Validé` après relecture et vérification. La validation finale n’est
   donc pas cohérente au sein du document.
3. **La couverture frontend est isolée.** Son fixture remplace `api_client.list_items`. Les tests
   vérifient les décisions de rendu et les arguments envoyés, mais pas la communication HTTP réelle
   ni un parcours de pages sur des résultats backend réels.
4. **Le scénario « catalogue non vide, recherche sans résultat » n’est pas entièrement établi par
   le test frontend.** Le test de message fournit une réponse vide simulée; il vérifie la branche
   `q` actif, pas l’existence d’autres annonces dans le catalogue. Le test backend de description
   seule vérifie un résultat vide pour cette requête, mais ne relie pas ce cas au rendu frontend.
5. **Le cas « dernière page » frontend utilise un mock indépendant de l’offset.** Le fixture renvoie
   la même liste quel que soit `skip`; l’assertion vérifie l’absence de « Suivante » quand au plus
   20 éléments sont renvoyés, pas que la page demandée soit réellement la dernière d’un catalogue.
   La pagination backend avec offsets est, elle, testée directement.
6. **Origine des validations.** Les sorties fournies indiquent 97 tests backend et 6 tests frontend
   réussis. L’utilisateur rapporte également avoir validé manuellement les scénarios sur localhost.
   Ni les tests ni la recette manuelle n’ont été rejoués indépendamment dans cette revue; voir les
   [preuves de validation](../preuves/validation-finale.md).

## Améliorations possibles

- Ajouter un test d’intégration frontend et backend ou une recette navigateur documentée pour
  confirmer ensemble la recherche, la pagination réelle et la conservation de `q`.
- Faire renvoyer au test frontend des résultats dépendant de l’offset pour simuler de vrais
  première, dernière et hors-limites pages.
- Mettre à jour le plan après validation finale afin de refléter l’existence de la suite frontend
  et de clarifier son statut.
