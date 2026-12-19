# 02 — Planification

## Métadonnées

- **Date :** 2026-12-18.
- **Rôle observé :** session Copilot consacrée au plan technique. Le profil de dépôt [planificateur.agent.md](../../../../.github/agents/planificateur.agent.md) existe; le transcript ne permet pas de confirmer à lui seul que ce profil précis a été invoqué.
- **Source :** session locale « Plan technique pour avis sur prêteurs », `5c4a8c9a-7ba4-4965-a448-c38da7ce4faa`, tours en UTC.
- **Objectif :** produire un plan séquencé du MVP après lecture de la fiche et du code; réviser le plan selon les retours humains.
- **Fichiers concernés :** `AGENTS.md`, la fiche alors située sous `docs/features/avis-preteurs/avis-preteurs.md`, le template de plan, le code de réservation et le plan final [plan.md](../plan.md).

## Prompt initial exact — 2026-12-18 21:08:51 UTC

```text
[plan-implementation.md](file:///run/media/camille/Acer/Users/camil/Documents/GitHub/full-stack-application-projet/projet-demo/docs/features/template/plan-implementation.md) Lis d'abord `AGENTS.md`, puis `docs/features/avis-preteurs/fiche.md` et les parties pertinentes du code existant (modèles, schémas, repositories, services, routes, migrations et tests).

À partir de la fiche validée et de l'architecture réelle du projet, prépare un plan technique d'implémentation de la fonctionnalité « avis sur les prêteurs ».

Contraintes :

- Ne modifie aucun fichier et ne commence pas l'implémentation.
- Respecte strictement le périmètre MVP de la fiche.
- Commence par le prérequis : permettre au propriétaire de clôturer une réservation.
- Organise les étapes dans l'ordre des dépendances, de la base de données jusqu'au frontend.
- Pour chaque étape, indique les fichiers concernés, les changements attendus, les dépendances et une commande ou vérification exécutable.
- Prévois une migration Alembic créant la table `avis`, avec une contrainte `UNIQUE` sur la réservation, une contrainte `CHECK` sur la note et les clés étrangères nécessaires. Décris aussi le `downgrade`.
- Vérifie dans le code existant les statuts de réservation réellement utilisés. Ne suppose pas qu'un statut ou une route existe sans l'avoir vérifié.
- Ajoute un tableau de traçabilité reliant chaque critère d'acceptation de la fiche à une étape du plan et à sa vérification. Aucun critère ne doit manquer.
- N'ajoute aucune fonctionnalité hors MVP.
Présente le plan complet dans la conversation, avec le statut « Brouillon ». Signale les incohérences, dépendances manquantes et questions non résolues. Attends ma validation avant toute modification du dépôt.
```

## Corrections humaines exactes

### Tour 1 — 2026-12-18 21:31:23 UTC

```text
J'ai relu ton plan. La structure générale et l'ordre des étapes me conviennent, mais je souhaite plusieurs corrections avant validation.


2. **Pas de nouvelles règles métier implicites :** la limite de 50 mots et l'arrondi à un chiffre après la virgule ne doivent pas être ajoutés sans décision explicite dans la fiche. Signale les choix qui restent à trancher plutôt que de les imposer.
3. **Identité et confidentialité :** vérifie la cohérence avec le modèle User actuel Propose la solution la plus simple compatible avec la fiche et signale toute décision nécessaire.
4. **Conservation des avis :** distingue la conservation en base de la possibilité de continuer à afficher un avis après suppression d'un compte, d'un objet ou d'une réservation. Ne complexifie pas le MVP sans nécessité. Présente les conséquences de `ON DELETE SET NULL` et les décisions à confirmer.
5. **Migration :** ajoute des vérifications concrètes de `UNIQUE`, `CHECK`, des clés étrangères et du `downgrade`, sur une base de test isolée. Indique les commandes exactes sans risquer de supprimer les données de développement.
6. **Périmètre :** vérifie que chaque route et chaque modification frontend est nécessaire aux trois User Stories. Justifie notamment la route de lecture des réservations par le propriétaire.
7. **Traçabilité :** conserve tous les critères d'acceptation de la fiche et vérifie que chaque critère est associé à un test et à une étape.
Ne commence aucune implémentation et ne modifie aucun fichier. Présente une nouvelle version complète du plan, avec les questions qui restent à trancher. Garde le statut « Brouillon ».
```

### Tour 2 — 2026-12-18 21:46:53 UTC

```text
J'ai relu cette nouvelle version du plan. Elle est beaucoup plus cohérente avec ma fiche. Je souhaite encore les corrections suivantes avant validation :

1. **Identité :** je souhaite privilégier le champ `display_name` existant pour le MVP, plutôt que d'ajouter des champs nom et prénom. Propose la modification de la fiche nécessaire pour afficher le nom renseigné par l'emprunteur, sans exposer son adresse e-mail. Prévois un snapshot de ce nom dans l'avis.
2. **Arrondi :** la fiche doit être cohérente. Je retiens une moyenne arrondie à un chiffre après la virgule. Corrige le tableau des compromis et les critères concernés.
3. **Comptage des mots :** propose une règle simple et déterministe pour vérifier la limite de 50 mots, puis indique les tests de limites correspondants.
4. **Conservation :** conserve les avis et les informations d'identité nécessaires en base après suppression des entités liées. Le MVP n'a pas besoin de rendre consultables les avis d'un prêteur ou d'un objet supprimé. Précise les snapshots et les clés étrangères nécessaires.
5. **Lecture des réservations :** privilégie une route réservée au propriétaire pour retrouver les réservations de ses objets à clôturer, si le parcours existant de l'emprunteur suffit déjà à ce dernier.
6. **Migration :** corrige les commandes pour garantir que `MIGRATION_TEST_DATABASE_URL` est effectivement transmise aux conteneurs Docker. Vérifie également que `test_avis_migration.py` utilise exclusivement cette base dédiée et jamais la base habituelle des fixtures.
7. **Métrique :** la fiche mesure le nombre de prêts clôturés pendant deux périodes de six mois. Prévois un horodatage de clôture (`terminee_at` par exemple) dans la transition de réservation et dans la migration, sauf si tu proposes une autre solution fiable.
8. **Frontend :** complète la vérification par une recette fonctionnelle détaillée des parcours propriétaire, emprunteur et utilisateur non connecté. `curl /items` seul ne suffit pas.
9. **Traçabilité :** conserve les 19 critères et vérifie que chaque critère est couvert par un test. Ne laisse aucune règle métier contradictoire ou non décidée.
Présente le plan complet corrigé, ainsi que les éventuelles décisions qui nécessitent encore une modification de la fiche. Ne commence aucune implémentation et ne modifie aucun fichier. Garde le statut « Brouillon ».
```

## Réponses Copilot et corrections obtenues

- La première réponse a relevé les statuts existants (`active`, `annulee`, `terminee`) et l’absence de route de clôture. Elle a signalé un décalage entre le chemin de fiche demandé et le fichier trouvé.
- La deuxième version a révisé le périmètre et les vérifications, mais le cadrage d’identité, d’arrondi et de conservation restait à trancher.
- La réponse finale a incorporé les neuf corrections, conservé les 19 AC dans la traçabilité, organisé quatre étapes et ajouté l’isolement de la base de migration et une recette frontend. Le plan complet est dans [plan.md](../plan.md) et n’est pas recopié ici.

## Décisions humaines intégrées

La correction finale a fixé `display_name` sans e-mail, un snapshot de l’auteur, la moyenne à une décimale, le comptage déterministe des 50 mots, la conservation en base, le `terminee_at`, une liste de réservations réservée au propriétaire, des tests de migration isolés et une recette frontend détaillée.

La session de planification a produit le plan en conversation; l’historique Git montre ensuite le fichier de plan ajouté le 2026-12-18. Voir [chronologie-developpement.md](../chronologie-developpement.md).

**Prompt original non retrouvé :** éventuel appel de délégation à un sous-agent `planificateur`. Le prompt complet de planification utilisateur et les réponses du chat sont retrouvés, mais aucune trace accessible ne permet d’attribuer avec certitude ces réponses à un sous-agent précis.
