# 01 — Spécification

## Métadonnées

- **Source :** fichier de prompts retrouvé dans ce dossier; date et session non indiquées.
- **Objectif :** cadrer la fonctionnalité, puis finaliser la fiche avant la planification.

## Prompts retrouvés

### Prompt 1 — Cadrage initial

````text
Je souhaite développer une nouvelle fonctionnalité pour GearShare : la recherche d'annonces.

Utilise le skill `fiche-feature` pour cadrer cette fonctionnalité.

L'objectif est de permettre aux utilisateurs de rechercher des annonces à partir de leur titre, avec une recherche insensible à la casse.

Contraintes :
- Recherche vide : afficher toutes les annonces.
- Recherche sans résultat : afficher un message explicite.
- La recherche doit respecter les règles d'accès existantes.
- Le MVP ne comprend ni filtres avancés, ni tri, ni recherche dans les descriptions.

Respecte intégralement la démarche du skill :
1. Pose-moi les questions nécessaires avant de rédiger.
2. Explore le code existant pour comprendre l'architecture.
3. Identifie les fichiers et composants concernés.
4. Signale les éventuels prérequis techniques.
5. Rédige la fiche dans `docs/features/recherche-annonces/fiche.md`, à partir du template existant.

Ne commence surtout pas l'implémentation.
````

### Prompt 2 — Finalisation de la fiche

````text
Je souhaite finaliser la fiche fonctionnelle docs/features/recherche-annonces/fiche.md avant de passer à la planification.

Relis la fiche actuelle et applique les améliorations suivantes en respectant le skill fiche-feature et le template du projet.

1. User stories
Conserve US-01 et ajoute deux user stories distinctes :

US-02 : parcourir les résultats et accéder à toutes les annonces grâce à la pagination.

US-03 : comprendre l'absence de résultats, que la recherche ne retourne aucune annonce ou que le catalogue soit vide.
2. Critères d'acceptation

Répartis les critères existants entre les trois user stories.

Évite les doublons entre les critères de recherche vide et de pagination.

Ajoute un critère vérifiant qu'une recherche composée uniquement d'espaces est considérée comme vide.

Ajoute un critère vérifiant que les caractères spéciaux % et _ sont interprétés comme du texte ordinaire et ne déclenchent pas une correspondance élargie.

Vérifie que chaque user story possède des critères positifs et des critères couvrant les situations de refus ou d'absence de résultats.

Les critères doivent rester formulés du point de vue utilisateur, sans mentionner de routes API, de codes HTTP ou de détails d'implémentation.
3. Pagination
Vérifie dans le code existant comment le frontend peut connaître le nombre total de résultats et déterminer s'il existe une page suivante.
Ne suppose pas que cette information est déjà disponible.
Signale précisément les éventuels prérequis techniques dans l'évaluation technique.

4. Métrique
Conserve la métrique proposée, mais précise que son instrumentation est hors MVP et constitue une éventuelle évolution future.

5. Cohérence générale

Vérifie que les décisions de la section « Options et compromis » correspondent aux critères d'acceptation.
Vérifie que le périmètre reste limité à la recherche par titre, insensible à la casse, avec pagination.
Ne rajoute aucune fonctionnalité non demandée.
Conserve les éléments techniques déjà identifiés lorsqu'ils sont confirmés par le code.
6. Livrable
Mets à jour directement docs/features/recherche-annonces/fiche.md en conservant la structure du template.
Ne modifie aucun fichier de code.
Ne crée aucun plan d'implémentation.
Ne commence aucune implémentation.

À la fin, présente-moi :

Les modifications effectuées.
Les éventuels points qui restent à trancher.
Les critères d'acceptation retenus.
Laisse le statut de la fiche à « brouillon » : je souhaite effectuer une dernière relecture avant de la valider. fiche.m
````