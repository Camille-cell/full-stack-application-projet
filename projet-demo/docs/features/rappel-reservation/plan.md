# Plan d’implémentation — Rappels de réservation

**Fiche** : `fiche.md`  
**Statut** : **à valider**

## 1. Rappel du périmètre

- **User stories couvertes** : US-01, US-02 et US-03.
- **Hors plan** : notifications automatiques, courriels, notifications push, tâches planifiées, nouveau statut de réservation, approbation par le prêteur, autres indicateurs de tableau de bord.
- Les réservations `active` sont considérées confirmées. Les réservations `annulee` et `terminee` ne produisent aucun rappel.
- Le tableau de bord couvre toutes les réservations pertinentes, sans se limiter à la pagination de l’historique.
- Le jour courant est déterminé dans le fuseau `Europe/Paris`. Les tests injectent une date de référence pour rester indépendants de la date réelle.

## 2. Décisions retenues

- Aucun changement de schéma ni migration : le modèle existant contient déjà les dates, les statuts et l’horodatage de clôture.
- Les règles de rappel et de clôture appartiennent au service ; le repository se limite aux requêtes.
- L’API expose les rappels par une route authentifiée `GET /reservations/rappels`, protégée par `CurrentUser`. Elle ne retourne que les réservations où l’utilisateur est emprunteur ou propriétaire du matériel.
- Le nom affiché de l’emprunteur est fourni uniquement au prêteur concerné. Aucune adresse électronique n’est exposée.
- La date de référence de production est la date civile obtenue avec `datetime.now(ZoneInfo("Europe/Paris")).date()`. Elle est injectée ou remplacée dans les tests, sans paramètre correspondant exposé à l’API.
- Les trois situations sont calculées à partir des dates civiles, sans statut exclusif qui masquerait une échéance pertinente :
  - **Début imminent** : réservation active avec `date_debut` comprise entre aujourd’hui et aujourd’hui + 7 jours, bornes incluses. Si le début est aujourd’hui, afficher « Commence aujourd’hui » ; sinon, afficher le nombre de jours.
  - **Fin à suivre** : pour un prêt commencé (`date_debut <= aujourd’hui`) et non échu (`date_fin >= aujourd’hui`), afficher le compte à rebours de fin. Si `date_fin` est aujourd’hui, afficher « Se termine aujourd’hui » ; sinon, afficher les jours restants. La fiche ne limite pas ce compte à rebours à une fenêtre de sept jours.
  - **À clôturer** : si `date_fin < aujourd’hui`, afficher le rappel. Seul le prêteur dispose de l’action de clôture ; la règle est vérifiée par le backend.
- Ces indications portent sur des échéances distinctes : une réservation qui commence aujourd’hui peut aussi afficher son compte à rebours de fin sur la même carte, sans créer deux cartes ni la rendre clôturable. « À clôturer » ne s’applique jamais lorsque la fin est aujourd’hui.
- La clôture est autorisée au prêteur si et seulement si la réservation est active et `date_fin < aujourd’hui` dans `Europe/Paris`. Le service retourne `409` si elle est inactive ou si la date n’est pas passée.
- L’accueil devient un tableau de bord pour l’utilisateur connecté ; les visiteurs sont dirigés vers le catalogue. La route `/items` et les autres routes d’annonces restent accessibles séparément.
- Pour le prêteur, les prêts clôturables apparaissent avant les autres rappels, puis les échéances sont ordonnées selon la règle retenue par la fiche.

## 3. Étapes

### Étape 1 — Calculer les rappels et agréger les réservations

- **Objectif** : produire les rappels des réservations actives de l’emprunteur et des objets du prêteur avec des calculs de dates cohérents.
- **Fichiers concernés** :
  - `reservation.py — modèle`
  - `item.py — modèle`
  - `user.py — modèle`
  - `reservation.py — repository`
  - `reservation.py — service`
  - Nouveau : `backend/tests/test_reservation_reminders.py`
- **Changements attendus** :
  - Ajouter une requête ciblée sur les réservations `active` de l’utilisateur, qu’il soit emprunteur ou propriétaire de l’objet, avec les relations nécessaires chargées.
  - Exclure les débuts au-delà de J+7 tout en conservant les prêts commencés, y compris ceux échus qui restent à clôturer.
  - Calculer les indications de début, de fin et de clôture selon les règles de la section 2. Ne pas calculer le compte à rebours de fin pour une réservation qui n’a pas commencé.
  - Injecter une date de référence dans le calcul du service pour les tests ; utiliser `Europe/Paris` par défaut en production.
  - Calculer les priorités de tri sans charger l’historique complet.
- **Tests à écrire** : couvrir J+7, J+0, J+8, la fin aujourd’hui, le compte à rebours d’un prêt commencé, l’échéance passée et les statuts exclus. Tester également une réservation commençant aujourd’hui avec une fin future : une seule réservation, ses indications de début et de fin, aucune clôture.
- **Critères couverts** : AC-01.1 à AC-01.8, AC-02.1 et AC-02.2.
- **Vérification** :
  ```bash
  docker compose exec backend pytest -q tests/test_reservation_reminders.py
  ```

### Étape 2 — Exposer les rappels par une API authentifiée

- **Objectif** : fournir au frontend le résultat calculé sans exposer de réservations à un tiers.
- **Fichiers concernés** :
  - `reservations.py — routes backend`
  - `reservation.py — schémas`
  - `main.py — application API`
  - Nouveau ou adapté : `backend/tests/test_reservation_reminders.py`
- **Changements attendus** :
  - Définir un schéma de lecture contenant les informations nécessaires aux cartes de rappel et à l’action de clôture.
  - Ajouter `GET /reservations/rappels` avec `CurrentUser`.
  - Retourner le nom affiché de l’emprunteur au prêteur concerné uniquement ; ne pas inclure son courriel.
  - Vérifier que la route retourne exclusivement les réservations pertinentes de l’utilisateur. Une requête anonyme reçoit `401`.
- **Tests à écrire** :
  - `test_ac_02_1_rappels_preteur_nom_affiche_sans_email`
  - `test_ac_02_6_api_rappels_limites_aux_participants`
  - `test_ac_03_3_api_rappels_anonyme_refusee`
- **Critères couverts** : AC-02.1, AC-02.6 (consultation privée) et AC-03.3.
- **Vérification** :
  ```bash
  docker compose exec backend pytest -q tests/test_reservation_reminders.py
  ```

### Étape 3 — Appliquer la règle de clôture dans le service

- **Objectif** : autoriser uniquement le prêteur à clôturer une réservation active dont la date de fin est passée à Paris.
- **Fichiers concernés** :
  - `reservation.py — service`
  - `test_reservation.py — tests backend`
  - `conftest.py — fixtures backend`
- **Changements attendus** :
  - Garder dans le service le contrôle de ressource, d’identité, de statut et de date ; refuser avec `409` si la réservation n’est pas active ou si `date_fin >= date_reference`.
  - Préserver les réponses existantes : `404` pour une réservation absente et `403` pour un non-prêteur.
  - Adapter la fixture future actuellement utilisée par un test de clôture réussie.
  - Utiliser la même source de date de référence `Europe/Paris` que pour les rappels ; injecter une date fixe dans les tests de service et d’API.
- **Tests à écrire ou adapter** :
  - `test_ac_02_3_cloture_pret_echu_par_preteur`
  - `test_ac_02_4_cloture_refusee_fin_aujourdhui_ou_future` — cas paramétrés pour aujourd’hui et une date future.
  - `test_ac_02_5_cloture_refusee_a_emprunteur`
  - `test_ac_02_6_cloture_refusee_a_tiers`
  - `test_ac_03_4_cloture_reservation_absente`
  - `test_ac_03_5_cloture_reservation_inactive`
- **Critères couverts** : AC-02.3 à AC-02.6 et AC-03.4 à AC-03.5.
- **Vérification** :
  ```bash
  docker compose exec backend pytest -q tests/test_reservation.py tests/test_reservation_reminders.py
  ```

### Étape 4 — Ajouter le tableau de bord sans retirer l’accès aux annonces

- **Objectif** : présenter les rappels à l’accueil des utilisateurs connectés tout en conservant le catalogue et les parcours d’annonces existants.
- **Fichiers concernés** :
  - `main.py — accueil frontend`
  - `api_client.py — client API frontend`
  - `reservations.py — routes frontend`
  - `base.html — navigation`
  - Nouveau : `frontend/app/templates/dashboard.html`
  - Nouveau : `frontend/tests/test_dashboard.py`
  - Tests de régression existants : `test_items.py`
- **Changements attendus** :
  - Ajouter au client API l’appel authentifié à `GET /reservations/rappels`.
  - Pour un utilisateur connecté, rendre le tableau de bord sur `/`. Pour un visiteur, conserver l’accès au catalogue public via `/items`.
  - Ne pas remplacer ni rediriger la route `/items` : le lien de navigation vers le catalogue et les routes d’annonces restent disponibles pour les utilisateurs connectés et les visiteurs.
  - Afficher une carte par réservation et les indications pertinentes : début imminent, fin à suivre, ou prêt à clôturer. Une fin aujourd’hui ne présente pas l’action de clôture.
  - N’afficher l’action « Clôturer » que pour le prêteur d’un prêt échu ; laisser le backend arbitrer et traiter les erreurs `403`, `404` et `409`.
  - Ne pas afficher la section de rappels si aucun rappel n’est retourné.
- **Tests à écrire** :
  - `test_ac_01_9_accueil_masque_section_sans_rappels`
  - `test_ac_01_6_emprunteur_voit_rappel_echu_sans_action`
  - `test_ac_02_3_preteur_peut_cloturer_depuis_dashboard`
  - `test_ac_02_6_dashboard_ne_revele_pas_reservation_tierce`
  - `test_ac_03_1_accueil_connecte_affiche_dashboard`
  - `test_ac_03_2_visiteur_accueilli_sur_catalogue`
  - `test_catalogue_reste_accessible_depuis_dashboard` — vérifie que `/items` et son contenu restent accessibles depuis une session connectée.
  - Réutiliser les tests existants du catalogue et exécuter la suite frontend pour détecter les régressions sur les autres parcours couverts.
- **Critères couverts** : AC-01.6, AC-01.9, AC-02.3, AC-02.5, AC-02.6, AC-03.1 et AC-03.2.
- **Vérification** :
  ```bash
  cd frontend && pytest -q
  ```

## 4. Traçabilité critères → tests

| Critère | Test | Étape |
|---|---|---:|
| AC-01.1 | `test_ac_01_1_debut_exactement_a_sept_jours` | 1 |
| AC-01.2 | `test_ac_01_2_debut_dans_fenetre_et_jours_affiches` | 1 |
| AC-01.3 | `test_ac_01_3_debut_aujourdhui` | 1, 4 |
| AC-01.4 | `test_ac_01_4_compte_fin_pour_pret_commence` | 1 |
| AC-01.5 | `test_ac_01_5_fin_aujourdhui` | 1 |
| AC-01.6 | `test_ac_01_6_emprunteur_voit_rappel_echu_sans_action` | 1, 4 |
| AC-01.7 | `test_ac_01_7_exclut_annulees_et_terminees` | 1 |
| AC-01.8 | `test_ac_01_8_exclut_debut_apres_sept_jours` | 1 |
| AC-01.9 | `test_ac_01_9_accueil_masque_section_sans_rappels` | 4 |
| AC-02.1 | `test_ac_02_1_rappels_preteur_nom_affiche_sans_email` | 1, 2 |
| AC-02.2 | `test_ac_02_2_clotures_puis_echeances_proches` | 1 |
| AC-02.3 | `test_ac_02_3_cloture_pret_echu_par_preteur`, `test_ac_02_3_preteur_peut_cloturer_depuis_dashboard` | 3, 4 |
| AC-02.4 | `test_ac_02_4_cloture_refusee_fin_aujourdhui_ou_future` | 3 |
| AC-02.5 | `test_ac_02_5_cloture_refusee_a_emprunteur` | 3, 4 |
| AC-02.6 | `test_ac_02_6_api_rappels_limites_aux_participants`, `test_ac_02_6_cloture_refusee_a_tiers`, `test_ac_02_6_dashboard_ne_revele_pas_reservation_tierce` | 2, 3, 4 |
| AC-03.1 | `test_ac_03_1_accueil_connecte_affiche_dashboard` | 4 |
| AC-03.2 | `test_ac_03_2_visiteur_accueilli_sur_catalogue` | 4 |
| AC-03.3 | `test_ac_03_3_api_rappels_anonyme_refusee` | 2 |
| AC-03.4 | `test_ac_03_4_cloture_reservation_absente` | 3 |
| AC-03.5 | `test_ac_03_5_cloture_reservation_inactive` | 3 |

Les tests de bornes de date utilisent une date injectée, et non la date système. Les cas qui vérifient la séparation des indications de début et de fin peuvent partager une réservation de test, sans dupliquer les tests d’API ou de rendu.

## 5. Migration et retour arrière

- **Migration** : aucune. Le schéma actuel suffit ; aucune donnée existante ne doit être transformée.
- **Retour arrière** : retirer la route et les schémas de rappels, l’agrégation et les calculs, puis les changements frontend. Les données de réservation ne changent pas.
- Le retrait de la règle de clôture rétablirait la possibilité de clôturer avant l’échéance ; il doit être traité comme un retour de règle métier distinct du retrait du tableau de bord.

## 6. Recette manuelle

1. Vérifier qu’un début à J+7 est inclus, qu’un début à J+8 est exclu et qu’un début aujourd’hui affiche « Commence aujourd’hui ».
2. Vérifier qu’un prêt commencé affiche son compte à rebours de fin ; si le début est aujourd’hui, les indications de début et de fin apparaissent sur la même carte.
3. Vérifier la fin aujourd’hui, puis la fin passée : aucun bouton de clôture à la date de fin ; rappel à clôturer ensuite, avec action prêteur uniquement.
4. Vérifier que les réservations annulées et terminées sont absentes des rappels.
5. Comme prêteur, vérifier les dates, le nom affiché de l’emprunteur sans courriel et l’ordre des rappels ; clôturer un prêt échu et vérifier qu’il disparaît.
6. Tenter de clôturer un prêt dont la fin est aujourd’hui ou future : vérifier le conflit. Tenter comme emprunteur et comme tiers : vérifier le refus attendu.
7. Vérifier qu’un tiers ne voit aucune réservation privée et qu’une réservation inexistante retourne `404`.
8. Vérifier l’API anonyme (`401`), l’accueil visiteur, puis l’accueil connecté.
9. Depuis une session connectée, naviguer du tableau de bord vers `/items`, ouvrir une annonce et vérifier que les autres parcours existants restent accessibles.