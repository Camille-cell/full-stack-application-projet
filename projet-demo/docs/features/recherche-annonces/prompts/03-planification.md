# 03 — Planification

## Métadonnées

- **Source :** fichier retrouvé sous le nom `03-implémentation`; date et session non indiquées.
- **Rôle observé dans le contenu :** demande de planification, pas demande d’implémentation.
- **Objectif :** produire le plan d’implémentation après exploration de la fiche et du code.

## Prompt original

````text
Tu es l'agent planificateur. À partir de la fiche de feature `docs/features/recherche-annonces/fiche.md`, génère un plan d'implémentation détaillé pour la feature « Recherche d'annonces ».

Respecte les consignes suivantes :

**1. Explorer avant de planifier**

- Lis les consignes du projet (`AGENTS.md`) et les éventuelles instructions applicables.
- Examine le code existant dans les couches backend et frontend, ainsi que les tests concernés.
- Vérifie les comportements déjà présents : recherche, pagination, visibilité publique des annonces et gestion des résultats vides.
- Ne suppose pas qu'une fonctionnalité est absente sans avoir vérifié le code.
**2. Construire un plan progressif**

- Organise les étapes dans un ordre logique, de la base de données et du backend vers le frontend.
- Chaque étape doit être réalisable indépendamment des étapes suivantes.
- Pour chaque étape, précise les fichiers concernés, les modifications à effectuer et les tests ou vérifications exécutables permettant de la valider.
- Prévois les tests des critères fonctionnels et des cas limites.
- Vérifie notamment le traitement des recherches insensibles à la casse, des recherches partielles, des espaces, ainsi que des caractères `%` et `_` qui doivent être traités littéralement.
- Prévois la vérification de la pagination, notamment l'accès à toutes les annonces correspondantes et l'absence de navigation vers une page inexistante.
- Prévois les deux états distincts : catalogue vide et recherche sans résultat.
**3. Respecter strictement le MVP**

- La recherche porte uniquement sur le titre des annonces.
- La recherche est partielle et insensible à la casse.
- Une recherche vide ou composée uniquement d'espaces affiche toutes les annonces.
- La consultation reste publique, pour les visiteurs comme pour les utilisateurs connectés.
- La pagination doit être conservée et fonctionner avec la recherche.
- N'ajoute aucune recherche dans la description, aucun filtre avancé, aucun tri supplémentaire ni aucune modification des règles de visibilité.
- Aucune migration de base de données n'est attendue sauf si ton exploration démontre une nécessité réelle. Justifie toute proposition de migration.
**4. Traçabilité et qualité**

- Termine par un tableau de traçabilité reliant chaque critère d'acceptation de la fiche à une ou plusieurs étapes du plan.
- Aucun critère ne doit être oublié et aucune ligne ne doit rester vide.
- Chaque étape doit comporter une vérification concrète et exécutable.
- Signale les dépendances éventuelles et les choix techniques qui restent à confirmer.
**5. Livrable**
Enregistre le plan complet dans `docs/features/recherche-annonces/plan.md`, en utilisant le modèle de plan du projet s'il existe.

Ne modifie aucun fichier de code, ne crée aucune migration et ne commence pas l'implémentation. Ton seul livrable est le plan d'implémentation.

Laisse le statut du plan en brouillon : je le relirai et le validerai séparément.
````