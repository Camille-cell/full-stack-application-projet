# Plan d’implémentation — Avis sur les prêteurs

**Statut : Vlaidée**  
**Périmètre :** MVP — US-01, US-02 et US-03. Aucun fichier n’a été modifié; aucune migration ni aucun test n’a été exécuté.

## 1. Constat sur l’existant

Les statuts permis sont `active`, `annulee` et `terminee`, dans le `modèle Reservation` et la `migration initiale`. Il ne faut donc pas ajouter de migration pour créer le statut `terminee`. En revanche, `ReservationUpdate` n’autorise que `annulee`, et la `route réservation existante` ne clôture pas de prêt.

Le modèle `User` a déjà `display_name` et `email`. Le plan utilise et snapshotte seulement `display_name`; **aucun email ne sera exposé ou copié dans un avis**.

Enfin, `conftest.py` crée et supprime toutes les tables de `TEST_DATABASE_URL` à la fin de la session. Les tests de migration devront être isolés de cette fixture.

## 2. Clarifications proposées à intégrer dans la fiche

Avant validation du plan, je propose les modifications documentaires suivantes, sans les appliquer :

1. **Identité dans AC-03.1 :** remplacer la demande de nom et prénom distincts par « le nom affiché (`display_name`) de chaque emprunteur ». Ne pas afficher l’adresse mail.
2. **Snapshots et confidentialité :** préciser dans l’évaluation technique que le `display_name` de l’auteur est copié dans l’avis et conservé si le compte est supprimé; l’adresse mail n’est pas copiée.
3. **Arrondi :** remplacer, dans le tableau des compromis, « au demi-point le plus proche » par « à un chiffre après la virgule », pour correspondre à AC-03.1.
4. **Comptage des mots — règle proposée :** après suppression des espaces de début et de fin, chaque séquence non vide séparée par un ou plusieurs caractères d’espacement compte comme un mot (`str.split()` en Python). La ponctuation reste attachée au mot. Un commentaire vide ou composé uniquement d’espaces est traité comme absent. Inscrire cette définition dans la fiche pour qu’AC-02.7 soit déterministe.
5. **Métrique :** préciser que la date réelle de clôture est enregistrée dans `terminee_at`; noter aussi que cette colonne ne reconstituera pas les clôtures passées.

Ainsi, le brouillon retient une seule règle d’arrondi et une règle explicite de comptage; il n’utilise ni nom/prénom ajoutés au modèle ni adresse mail.

## 3. Étapes d’implémentation

### Étape 1 — Ajouter l’horodatage et permettre au propriétaire de clôturer

**Objectif :** rendre la clôture effective et enregistrer son horodatage pour la métrique.

**Fichiers concernés :**
- `Modèle réservation`
- `Service réservation`
- `Repository réservation`
- `Route réservation`
- `Route objets API`
- `Tests réservation`
- Nouvelle migration ajoutant `terminee_at`.

**Changements attendus :**
- Ajouter `terminee_at`, nullable et timezone-aware. La clôture d’une réservation `active` enregistre l’heure côté base; ce champ reste nul pour les autres statuts. Ne pas fabriquer d’horodatage rétroactif à partir de `date_fin`.
- Ajouter `POST /reservations/{reservation_id}/cloturer`. Le service vérifie l’existence, l’ownership et le statut avant de passer à `terminee`.
- Ajouter `GET /items/{item_id}/reservations/actives`, réservé au propriétaire de l’objet et ne retournant que les réservations actives. Cette lecture est nécessaire au parcours US-01 : la liste existante est filtrée par emprunteur et le prêteur ne peut actuellement pas retrouver les réservations reçues. Le parcours de l’emprunteur continuera d’utiliser sa liste existante.
- Conserver les erreurs attendues : réservation absente `404`, utilisateur non propriétaire `403`, statut non actif `409`; authentification invalide `401`.
- Ne pas élargir le `PATCH` d’annulation ni modifier les statuts existants.

**Dépendances :** aucune migration préalable; le statut `terminee` existe déjà. La migration terminee_at de l'étape 1 est appliquée avant les tests de clôture, et la migration avis de l'étape 2 descend bien de celle-ci.

**Tests :** AC-01.1 à AC-01.5. Ajouter aussi un test de permission pour la liste du propriétaire, sans modifier la visibilité de l’historique global.

**Vérification :**
```bash
docker compose exec backend pytest -q tests/test_reservation.py
```

### Étape 2 — Créer `avis` et valider sa migration isolément

**Objectif :** conserver les avis malgré la suppression de leurs entités liées, tout en garantissant l’unicité et la validité de la note en base.

**Fichiers concernés :**
- Nouveau `backend/app/models/avis.py`
- `Registre des modèles`
- `Configuration Alembic`
- Nouvelle migration `backend/alembic/versions/<revision>_create_avis.py`
- `Fixture pytest`
- Nouveau `backend/tests/test_avis_migration.py`

**Changements attendus :**
- Créer `avis` avec `reservation_id` nullable et `UNIQUE`, `emprunteur_id`, `preteur_id`, une note, un commentaire facultatif et `emprunteur_display_name_snapshot`.
- Ajouter les FKs vers réservation et utilisateurs avec `ON DELETE SET NULL`, sur des colonnes nullables. Aucune suppression d’entité liée ne doit supprimer la ligne d’avis.
- Ne pas ajouter de FK vers l’objet : la réservation fournit ce lien tant qu’elle existe. Après suppression, la conservation de la ligne et du snapshot suffit au MVP; les avis des objets ou prêteurs supprimés n’ont pas à rester consultables.
- Ajouter `CHECK(note BETWEEN 1 AND 5)`. Le commentaire reste validé par le schéma/service selon la règle de mots proposée; ne pas tenter un comptage linguistique en SQL.
- Dans `upgrade()`, créer la table, contraintes et index de lecture nécessaires. Dans `downgrade()`, supprimer la table; cette opération supprime les avis de la base rétrogradée.
- Rendre la fixture `prepare_test_database` non automatique. Les tests API qui utilisent `db` continueront de déclencher la fixture par dépendance; `test_avis_migration.py` n’utilisera ni `db`, ni `TEST_DATABASE_URL`, ni les tables de la fixture. Garantir que les tests API continuent à préparer leur base et que les tests de migration restent totalement isolés.

**Dépendances :** étape 1; fiche mise à jour pour confirmer le snapshot `display_name` et la règle de comptage.

**Vérifications concrètes :** `test_avis_migration.py`, sans conftest de fixture, doit lire exclusivement `MIGRATION_TEST_DATABASE_URL`, refuser son absence, et vérifier que sa base n’est ni `DATABASE_URL` ni `TEST_DATABASE_URL`. Après migration, les tests vérifient :
- présence de la contrainte `UNIQUE` sur `reservation_id`;
- refus d’un second avis lié à la même réservation;
- présence et application du `CHECK` sur la note;
- présence des trois FKs et de leur action `SET NULL`;
- rejet de références invalides;
- conservation de la ligne et du snapshot après suppression d’entités liées.

**Préparer la base isolée :** depuis `projet-demo/`, démarrer le service PostgreSQL puis créer une base distincte. `createdb` échoue si ce nom existe déjà; il ne remplace pas une base existante.

```bash
docker compose up -d db
docker compose exec -T db sh -lc 'createdb -U "$POSTGRES_USER" gearshare_avis_migration_test'
```

Ajouter localement, dans `.env` non versionné, `MIGRATION_TEST_DATABASE_URL` pointant sur `gearshare_avis_migration_test` via l’hôte Compose `db`. Les services `migrate` et `backend` chargent ce fichier via `env_file`; les gardes `test -n` ci-dessous font échouer la commande si la variable n’est pas transmise.

```bash
docker compose run --rm --no-deps --entrypoint sh migrate -c \
  'test -n "$MIGRATION_TEST_DATABASE_URL" && DATABASE_URL="$MIGRATION_TEST_DATABASE_URL" alembic upgrade head'
docker compose run --rm --no-deps --entrypoint sh backend -c \
  'test -n "$MIGRATION_TEST_DATABASE_URL" && pytest -q tests/test_avis_migration.py'
```

Le test migration compare également les URLs de base pour empêcher un repli vers la base habituelle des fixtures. La fixture `prepare_test_database` n’étant plus automatique, ce fichier n’appelle pas non plus `drop_all()` sur `TEST_DATABASE_URL`.

**Vérifier le downgrade de la dernière migration**, uniquement sur cette base dédiée. Après avoir vérifié que la révision courante est la migration `avis`, `downgrade -1` revient à la migration précédente (`terminee_at`) :

```bash
docker compose run --rm --no-deps --entrypoint sh migrate -c \
  'test -n "$MIGRATION_TEST_DATABASE_URL" && DATABASE_URL="$MIGRATION_TEST_DATABASE_URL" alembic downgrade -1'
docker compose run --rm --no-deps --entrypoint sh migrate -c \
  'python -c "import os; from sqlalchemy import create_engine, inspect; assert not inspect(create_engine(os.environ[\"MIGRATION_TEST_DATABASE_URL\"])).has_table(\"avis\")"'
docker compose run --rm --no-deps --entrypoint sh migrate -c \
  'DATABASE_URL="$MIGRATION_TEST_DATABASE_URL" alembic upgrade head'
```

Le test d’absence de table après downgrade prouve que le `downgrade()` a supprimé `avis`; l’upgrade final valide le retour au schéma courant. Aucun `dropdb` ni downgrade sur la base de développement n’est prévu.

### Étape 3 — Implémenter dépôt et consultation des avis

**Objectif :** appliquer les règles d’éligibilité et fournir la réputation authentifiée.

**Fichiers concernés :**
- Nouveaux `backend/app/repositories/avis.py`, `backend/app/services/avis.py`, `backend/app/schemas/avis.py`, `backend/app/routers/avis.py`
- `Enregistrement des routes`
- Nouveau `backend/tests/test_avis.py`

**Changements attendus :**
- `POST /reservations/{reservation_id}/avis` dérive l’auteur de `CurrentUser`, le prêteur de la réservation et enregistre le snapshot de son `display_name`. Aucun identifiant d’auteur ou de prêteur n’est accepté depuis le corps.
- Vérifier réservation existante, emprunteur associé et statut `terminee`; renvoyer les erreurs d’AC-02 avec les statuts prévus.
- Rejeter les notes qui ne sont pas des entiers de 1 à 5. Compter les mots avec la règle explicitée en section 2; 51 mots donnent `422`.
- Traduire un doublon en `409`, y compris si la contrainte unique est atteinte en base.
- `GET /users/{preteur_id}/avis` exige un utilisateur connecté et renvoie les avis, le nombre et la moyenne à un chiffre après la virgule. Pour zéro avis, renvoyer une moyenne absente. Un prêteur inexistant renvoie `404`.
- Ne créer aucune route de modification ou suppression. Ne retourner ni `email` ni `password_hash`.

**Dépendances :** étapes 1 et 2; règle de comptage ajoutée à la fiche.

**Tests :** AC-02.1 à AC-02.10 et AC-03.1 à AC-03.4, détaillés dans le tableau de traçabilité.

**Vérification :**
```bash
docker compose exec backend pytest -q tests/test_avis.py tests/test_reservation.py
```

### Étape 4 — Intégrer les parcours dans le frontend

**Objectif :** intégrer les trois histoires sur la fiche objet, sans nouvel écran de réputation.

**Fichiers concernés :**
- `Client API frontend`
- `Route réservations frontend`
- `Route objets frontend`
- `Template de détail`

**Changements attendus :**
- Ajouter au client API les appels de clôture, liste propriétaire, dépôt et consultation, en transmettant le jeton du cookie.
- Utiliser l’existant `GET /auth/me` pour déterminer si l’utilisateur est propriétaire; sinon, conserver le parcours actuel de liste des réservations de l’emprunteur.
- Afficher la clôture au propriétaire pour les réservations actives et le formulaire d’avis à l’emprunteur après clôture.
- Afficher le snapshot `display_name`, le commentaire, le nombre et la moyenne; l’absence d’avis n’affiche pas de moyenne.
- Ne pas afficher les avis aux visiteurs anonymes; proposer la connexion. Les commentaires restent échappés par le template.
- Corriger les appels concernés qui omettent actuellement le jeton ou ne correspondent pas aux signatures du client API.

**Vérification :**
```bash
docker compose up --build -d
curl -f http://localhost:8080/items
```
Ce `curl` n’est qu’un smoke test; la recette fonctionnelle ci-dessous est également obligatoire. Le frontend ne comporte pas actuellement de suite de tests dédiée.

## 4. Traçabilité critères → tests

| Critère | Test prévu | Étape |
|---|---|---:|
| AC-01.1 | `test_ac_01_1_cloturer_active_par_proprietaire` — statut `terminee` et `terminee_at` renseigné | 1 |
| AC-01.2 | `test_ac_01_2_cloture_sans_authentification` | 1 |
| AC-01.3 | `test_ac_01_3_cloture_par_non_proprietaire_refusee` | 1 |
| AC-01.4 | `test_ac_01_4_cloture_reservation_absente` | 1 |
| AC-01.5 | `test_ac_01_5_cloture_statut_non_actif_en_conflit` | 1 |
| AC-02.1 | `test_ac_02_1_emprunteur_depose_avis_associe_au_preteur` — auteur et prêteur issus du contexte, snapshot du nom affiché | 3 |
| AC-02.2 | `test_ac_02_2_avis_accepte_malgre_degradation_ou_desaccord` | 3 |
| AC-02.3 | `test_ac_02_3_avis_refuse_si_reservation_non_terminee` — couvrir `active` et `annulee` | 3 |
| AC-02.4 | `test_ac_02_4_avis_refuse_si_non_emprunteur` | 3 |
| AC-02.5 | `test_ac_02_5_avis_reservation_absente` | 3 |
| AC-02.6 | `test_ac_02_6_second_avis_en_conflit` | 3 |
| AC-02.7 | `test_ac_02_7_note_et_commentaire_aux_limites` — notes invalides; 50 mots acceptés, 51 refusés, espaces répétés et de bord ignorés selon la règle proposée | 3 |
| AC-02.8 | `test_ac_02_8_depot_avis_sans_authentification` | 3 |
| AC-02.9 | `test_ac_02_9_avis_sans_route_modification_ni_suppression` | 3 |
| AC-02.10 | `test_ac_02_10_avis_conserve_apres_suppression_entite_liee` — auteur, prêteur, objet et réservation; vérifier snapshot et FK nullifiées; les suppressions sont testées indépendamment et les données sont réinitialisées entre les scénarios | 3 |
| AC-03.1 | `test_ac_03_1_reputation_identite_nombre_commentaire_et_moyenne_une_decimale` | 3 |
| AC-03.2 | `test_ac_03_2_consultation_avis_sans_authentification` | 3 |
| AC-03.3 | `test_ac_03_3_preteur_sans_avis_sans_moyenne` | 3 |
| AC-03.4 | `test_ac_03_4_preteur_inexistant` | 3 |

Les 19 critères sont associés à un test et une étape. Les tests d’AC-02.7 appliquent la règle de comptage proposée; le tableau de compromis de la fiche doit être corrigé pour que l’attendu d’AC-03.1 soit sans ambiguïté.

## 5. Recette fonctionnelle frontend

Préparer un objet appartenant à Alice et une réservation emprunteur de Bob. Avoir aussi Charlie, utilisateur tiers. Le frontend actuel ne propose pas l’inscription; les comptes de recette doivent donc être préparés via le mécanisme de création existant. Ne pas utiliser de vrais noms ou adresses dans les données de test.

1. **Propriétaire (Alice)**
   - Se connecter puis ouvrir la fiche de son objet.
   - Vérifier que les réservations actives de cet objet sont listées et que seule une réservation active propose « Clôturer ».
   - Clôturer la réservation de Bob; vérifier le succès et le statut terminé.
   - Vérifier qu’une réservation annulée ou déjà terminée ne propose pas l’action.

2. **Emprunteur (Bob)**
   - Se connecter puis ouvrir la même fiche.
   - Vérifier que son historique reste limité à ses propres réservations et qu’il ne voit pas l’action de clôture.
   - Après clôture par Alice, déposer une note et un commentaire de 50 mots; vérifier la confirmation et l’affichage du nom `display_name`, sans email.
   - Vérifier qu’un commentaire de 51 mots et une note hors limites sont refusés; tenter un second dépôt et vérifier le conflit.
   - Vérifier qu’aucune action de modification ou suppression n’est présentée.

3. **Utilisateur connecté tiers (Charlie)**
   - Consulter la fiche et vérifier la réputation, le nombre et la moyenne à une décimale.
   - Vérifier qu’il ne peut ni clôturer la réservation d’Alice ni déposer un avis à la place de Bob.

4. **Visiteur anonyme**
   - Ouvrir la fiche : l’objet peut rester visible selon le comportement existant, mais aucun avis n’est affiché; l’interface invite à se connecter.
   - Tenter les routes API de consultation, dépôt et clôture sans jeton : vérifier `401`.
   - Vérifier qu’aucun nom ou email n’est exposé par une autre partie du rendu de la fiche.

## 6. Point restant sur la métrique

`terminee_at` permet de compter les clôtures réellement enregistrées dans les périodes futures, par exemple avec `statut = 'terminee'` et un intervalle `[début, fin)`. Les anciennes réservations `terminee` n’ont pas d’horodatage historique; `date_fin` est une date prévue et ne constitue pas un substitut fiable.
Si aucune source historique fiable ne permet de dater les anciennes clôtures, la comparaison des six mois précédant le lancement ne sera pas calculée. La mesure comparative commencera alors à la mise en place de terminee_at.