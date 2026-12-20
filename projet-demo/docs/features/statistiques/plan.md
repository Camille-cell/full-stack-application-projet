# Plan d’implémentation — Statistiques personnelles sur le dashboard

**Fiche** : [fiche.md](../statistiques/fiche.md)  
**Statut** : Camille Fahy

## 1. Rappel du périmètre

- **User stories couvertes** : US-01 à US-05.
- **MVP** :
  - Quatre compteurs d’activité : emprunts actifs et terminés, prêts actifs et terminés.
  - Nombre d’objets possédés, sans distinction de disponibilité.
  - Affichage de **tous** les objets possédés sur le dashboard, avec titre, disponibilité et lien vers leur fiche.
  - Lien « Voir tous mes objets » vers une page complète filtrée par propriétaire.
  - Ordre des sections : statistiques, objets possédés, rappels existants.
  - Graphique en barres instantané des quatre compteurs d’activité, fondé uniquement sur les valeurs renvoyées par l’API.
  - Gestion des erreurs par le mécanisme actuel, sans remplacer une donnée manquante par zéro.
- **Hors plan** : statistiques temporelles, historique après suppression, revenus, réputation et avis.
- La clarification apportée pendant la préparation du plan retient l’affichage de tous les objets sur le dashboard. La fiche validée n’est pas modifiée.
- Une demande d’amélioration visuelle postérieure ajoute le graphique instantané et l’harmonisation de l’interface. Cette évolution remplace le critère « sans graphique » pour le dashboard, sans introduire de série temporelle ni modifier les règles métier ou les données statistiques.

## 2. Décisions retenues

- Aucun changement de schéma ni migration : `Reservation` fournit l’emprunteur et le statut ; `Item` fournit le propriétaire, la disponibilité et la date de publication.
- Les compteurs sont calculés côté backend par agrégations SQL, séparément pour le rôle d’emprunteur et celui de prêteur. Les réservations sont comptées individuellement, y compris plusieurs réservations sur un même objet.
- Les statuts comptés sont exactement `active` et `terminee`. `annulee` est exclu. Les dates ne changent pas la catégorie : une réservation au statut `active` reste active qu’elle soit à venir, en cours ou échue mais non clôturée.
- L’identité vient exclusivement de `CurrentUser`/JWT ; aucune route ne reçoit d’identifiant de propriétaire fourni par le frontend.
- Ajouter `GET /dashboard`, authentifié, qui retourne les cinq valeurs numériques et la liste complète des objets à afficher. Ajouter `GET /items/mes`, authentifié et paginé, pour la page complète accessible depuis « Voir tous mes objets ».
- Placer la route API `/items/mes` avant la route dynamique `/items/{item_id}` afin qu’elle soit interprétée comme route statique.
- Trier les objets par `created_at DESC`, puis `id DESC` pour départager les dates identiques. Ne pas filtrer les objets selon `disponible`.
- La réponse de dashboard utilise des champs d’objet minimaux (`id`, `titre`, `disponible`) : elle évite de charger des relations inutiles. Les requêtes pour la page complète ne doivent pas créer de N+1.
- Les rappels continuent d’être chargés par leur appel existant. Une erreur pendant le chargement des statistiques, des objets ou des rappels remonte au handler global ; elle ne produit pas un dashboard présenté comme valide avec des zéros par défaut.
- Le graphique est une représentation frontend des quatre compteurs existants : les valeurs affichées restent les valeurs API et seule la longueur des barres est normalisée visuellement. Utiliser HTML/CSS ou SVG natif, sans bibliothèque graphique ni nouvelle dépendance.
- L’inventaire du dashboard reste complet et dans l’ordre `created_at DESC`, puis `id DESC` ; sa présentation met en valeur les éléments les plus récents sans supprimer les autres.

## 3. Étapes

### Étape 1 — Ajouter les requêtes de comptage et de liste personnelle

- **Objectif** : fournir les données persistées par des requêtes ciblées, sans récupérer toutes les réservations en mémoire.
- **Fichiers touchés** :
  - `backend/app/repositories/reservation.py`
  - `backend/app/repositories/item.py`
  - `backend/tests/test_dashboard.py` (nouveau)
- **Changements** :
  - Ajouter une agrégation des réservations par statut pour un `borrower_id`.
  - Ajouter une agrégation séparée par statut en joignant `Reservation` à `Item` et en filtrant par `Item.owner_id`.
  - Compter les réservations, pas les objets distincts ; éviter une requête avec un `OR` entre rôles qui pourrait rendre les résultats ambigus.
  - Ajouter le comptage des objets par `owner_id`, sans filtre de disponibilité.
  - Ajouter la liste des objets d’un propriétaire avec pagination et tri stable par date de publication décroissante. Prévoir son réemploi pour le dashboard et la page complète.
  - Les agrégations ignorent les réservations supprimées avec l’objet ou l’utilisateur par les clés étrangères et suppressions en cascade existantes.
- **Tests à écrire** :
  - Tests repository/service couvrant les deux rôles et les deux statuts comptés.
  - Cas avec plusieurs réservations sur le même objet, pour confirmer qu’elles comptent séparément.
  - Cas de réservations actives à venir, en cours et échues non clôturées.
  - Compte d’objets disponibles et indisponibles ; ordre des objets et égalité de dates.
  - Suppression d’un objet ou utilisateur et absence de ses réservations des comptes.
- **Critères couverts** : AC-01.1 à AC-01.8, AC-02.1.
- **Dépendances** : aucune.
- **Vérification** :
  ```bash
  docker compose exec backend pytest -q tests/test_dashboard.py
  ```

### Étape 2 — Exposer les données par des routes authentifiées

- **Objectif** : fournir au frontend les statistiques et les objets propres à l’utilisateur authentifié.
- **Fichiers touchés** :
  - `backend/app/schemas/dashboard.py` (nouveau)
  - `backend/app/services/dashboard.py` (nouveau)
  - `backend/app/routers/dashboard.py` (nouveau)
  - `backend/app/main.py`
  - `backend/app/routers/items.py`
  - `backend/app/services/item.py`
  - `backend/app/schemas/item.py`
  - `backend/tests/test_dashboard.py`
  - `backend/tests/test_item.py`
- **Changements** :
  - Créer le schéma de réponse dashboard : quatre compteurs d’activité, `objets_possedes`, et liste d’objets contenant les champs nécessaires au dashboard.
  - Ajouter `DashboardService` pour coordonner les repositories et construire la réponse. Garder les routers minces.
  - Ajouter `GET /dashboard` protégé par `CurrentUser`. Le service reçoit uniquement l’ID tiré de `current_user.id`.
  - Ajouter `GET /items/mes` protégé par `CurrentUser`, avec pagination bornée selon les conventions existantes et réponse de lecture des objets.
  - Déclarer `/items/mes` avant `/items/{item_id}`.
  - Ne pas modifier le comportement du catalogue public ni des routes de réservation.
- **Tests à écrire** :
  - `test_ac_04_1_dashboard_retourne_uniquement_les_donnees_personnelles`
  - `test_ac_04_2_routes_personnelles_refusent_les_requetes_anonymes`
  - `test_ac_04_3_identifiant_fourni_ne_change_pas_le_proprietaire_filtre`
  - `test_ac_02_1_compte_objets_independant_de_la_disponibilite`
  - Vérifier les bornes de pagination de `/items/mes` et l’absence d’objets d’un autre propriétaire.
- **Critères couverts** : AC-01.1 à AC-01.8, AC-02.1, AC-04.1 à AC-04.3.
- **Dépendances** : étape 1.
- **Vérification** :
  ```bash
  docker compose exec backend pytest -q tests/test_dashboard.py tests/test_item.py
  ```

### Étape 3 — Ajouter le client API et la page complète des objets personnels

- **Objectif** : permettre au frontend de charger les données privées et d’ouvrir la liste complète sans altérer le catalogue.
- **Fichiers touchés** :
  - `frontend/app/api_client.py`
  - `frontend/app/routers/items.py`
  - `frontend/app/templates/items/mes.html` (nouveau)
  - `frontend/tests/test_items.py`
  - `frontend/tests/conftest.py` si une fixture de mock API partagée est nécessaire
- **Changements** :
  - Ajouter les appels authentifiés vers `GET /dashboard` et `GET /items/mes`, en transmettant le jeton de session existant.
  - Ajouter la route frontend `/mes-objets`, qui appelle l’endpoint propriétaire sans accepter d’identifiant utilisateur depuis le navigateur.
  - Paginer cette page pour permettre de parcourir la totalité de l’inventaire, sans omettre les objets indisponibles.
  - Afficher titre, disponibilité et lien vers `/items/{id}`. Afficher un message explicite si la liste est vide.
  - Laisser remonter les `ApiError` au handler global ; ne pas convertir une erreur en liste vide.
- **Tests à écrire** :
  - `test_ac_02_2_page_mes_objets_affiche_tous_les_objets_et_leur_disponibilite`
  - `test_ac_04_1_page_mes_objets_transmet_le_jeton_sans_identifiant_utilisateur`
  - `test_ac_04_2_page_mes_objets_redirige_un_visiteur_vers_connexion`
  - Couvrir pagination, liens vers les fiches et message de liste vide.
- **Critères couverts** : AC-02.2, AC-02.3, AC-04.1 à AC-04.3.
- **Dépendances** : étape 2.
- **Vérification** :
  ```bash
  cd frontend && pytest -q tests/test_items.py
  ```

### Étape 4 — Intégrer statistiques et objets au dashboard

- **Objectif** : afficher les cinq indicateurs et l’inventaire avant les rappels existants.
- **Fichiers touchés** :
  - `frontend/app/main.py`
  - `frontend/app/static/style.css`
  - `frontend/app/templates/base.html`
  - `frontend/app/templates/dashboard.html`
  - `frontend/app/templates/erreur.html`
  - `frontend/app/templates/items/list.html`
  - `frontend/app/templates/items/mes.html`
  - `frontend/app/templates/items/detail.html`
  - `frontend/tests/test_dashboard.py`
  - `frontend/tests/test_items.py`
- **Changements** :
  - Pour l’utilisateur connecté, récupérer les données de `GET /dashboard` et conserver l’appel existant aux rappels.
  - Présenter les cinq cartes en grille : trois colonnes sur grand écran, deux sur tablette et une sur petit écran.
  - Ajouter un graphique en barres accessible pour les emprunts/prêts actifs/terminés. Afficher les valeurs API exactes, y compris quatre zéros, sans données fictives ni dépendance graphique.
  - Présenter tous les objets retournés en cartes, triés du plus récent au plus ancien, avec leur titre, leur disponibilité et un lien vers leur fiche.
  - Afficher un état vide si aucun objet n’est possédé ; laisser les compteurs valides à zéro si l’API les a effectivement retournés à zéro.
  - Ajouter le lien « Voir tous mes objets » vers `/mes-objets`.
  - Préserver la section de rappels et toutes ses actions, sous la section des objets. Ne pas masquer ni réinterpréter les rappels existants.
  - Si une récupération échoue, laisser le handler global afficher l’erreur ; ne pas rendre de compteurs ou de liste de substitution.
  - Moderniser les styles communs : navigation, tableaux responsives, formulaires, boutons, alertes, focus clavier et états interactifs. Conserver les routes et les actions POST existantes.
  - Garder le chargement CSS via le montage FastAPI `/static` existant ; aucune dépendance nouvelle.
- **Tests à écrire ou modifier** :
  - `test_ac_03_1_dashboard_affiche_cinq_cartes_et_graphique`
  - `test_ac_03_2_dashboard_affiche_zero_sans_activite`
  - `test_ac_02_2_dashboard_affiche_tous_les_objets_avec_liens_et_disponibilite`
  - `test_ac_02_3_dashboard_affiche_zero_et_message_sans_objet`
  - `test_ac_03_3_dashboard_ordonnes_statistiques_objets_rappels`
  - `test_ac_03_4_rappels_existants_conserves_apres_ajout_statistiques`
  - `test_ac_05_1_erreur_api_ne_devient_pas_des_statistiques_a_zero`
  - `test_ac_05_2_erreur_401_redirige_et_supprime_le_cookie`
  - Couvrir les liens, disponibilités, l’état vide et le parcours paginé de `/mes-objets`.
- **Critères couverts** : AC-02.2, AC-02.3, AC-03.1 à AC-03.4, AC-05.1 et AC-05.2.
- **Dépendances** : étapes 2 et 3.
- **Vérification** :
  ```bash
  cd frontend && pytest -q tests/test_dashboard.py tests/test_items.py
  ```

### Étape 5 — Valider les contrats et les régressions

- **Objectif** : confirmer que l’agrégation, l’isolation, l’interface et les rappels fonctionnent ensemble.
- **Fichiers touchés** :
  - Tests backend et frontend des étapes précédentes ; pas de changement applicatif prévu sauf correction directement liée à un échec.
- **Vérifications** :
  - Backend complet :
    ```bash
    docker compose exec backend pytest -q
    ```
  - Frontend complet :
    ```bash
    cd frontend && pytest -q
    ```
  - Vérifier les réponses OpenAPI pour les nouveaux schémas et les routes privées.
- **Critères couverts** : AC-01.1 à AC-05.2.
- **Dépendances** : étapes 1 à 4.

## 4. Traçabilité critères → tests

| Critère | Test prévu | Étape |
|---|---|---:|
| AC-01.1 | `test_ac_01_1_dashboard_compte_separement_les_quatre_indicateurs` | 1, 2 |
| AC-01.2 | `test_ac_01_2_emprunteur_compte_ses_reservations_selon_statut` | 1 |
| AC-01.3 | `test_ac_01_3_preteur_compte_les_reservations_de_ses_objets` | 1 |
| AC-01.4 | `test_ac_01_4_reservation_active_comptee_independamment_des_dates` | 1 |
| AC-01.5 | `test_ac_01_5_reservation_terminee_comptee_une_seule_fois` | 1 |
| AC-01.6 | `test_ac_01_6_reservation_annulee_exclue_des_compteurs` | 1 |
| AC-01.7 | `test_ac_01_7_reservations_d_un_meme_objet_comptees_separement` | 1 |
| AC-01.8 | `test_ac_01_8_reservations_supprimees_absentes_des_compteurs` | 1 |
| AC-02.1 | `test_ac_02_1_compte_objets_independant_de_la_disponibilite` | 1, 2 |
| AC-02.2 | `test_ac_02_2_dashboard_et_liste_affichent_tous_les_objets` | 3, 4 |
| AC-02.3 | `test_ac_02_3_dashboard_et_liste_affichent_etat_vide` | 3, 4 |
| AC-03.1 | `test_ac_03_1_dashboard_affiche_cinq_cartes_et_graphique` | 4 |
| AC-03.2 | `test_ac_03_2_dashboard_affiche_zero_sans_activite` | 4 |
| AC-03.3 | `test_ac_03_3_dashboard_ordonnes_statistiques_objets_rappels` | 4 |
| AC-03.4 | `test_ac_03_4_rappels_existants_conserves_apres_ajout_statistiques` | 4 |
| AC-04.1 | `test_ac_04_1_dashboard_retourne_uniquement_les_donnees_personnelles` | 2, 3 |
| AC-04.2 | `test_ac_04_2_routes_personnelles_refusent_les_requetes_anonymes` | 2, 3 |
| AC-04.3 | `test_ac_04_3_identifiant_fourni_ne_change_pas_le_proprietaire_filtre` | 2 |
| AC-05.1 | `test_ac_05_1_erreur_api_ne_devient_pas_des_statistiques_a_zero` | 4 |
| AC-05.2 | `test_ac_05_2_erreur_401_redirige_et_supprime_le_cookie` | 4 |

## 5. Migration et retour arrière

- **Migration** : aucune. Les colonnes et relations existantes suffisent.
- **Retour arrière** : retirer le router et le service dashboard, les méthodes de repository ajoutées, les appels API et les éléments de template propres aux statistiques/objets. Les tables et les réservations ne changent pas.
- Conserver le fonctionnement du dashboard et des rappels qui existait avant cette fonctionnalité.

## 6. Recette manuelle

1. Créer plusieurs réservations pour deux utilisateurs, avec les rôles emprunteur et propriétaire, et les statuts `active`, `terminee` et `annulee`.
2. Vérifier les quatre compteurs : les réservations actives à venir, en cours et échues non clôturées restent actives ; les terminées ne sont pas actives ; les annulées ne sont comptées nulle part.
3. Vérifier que plusieurs réservations sur un même objet sont comptées séparément.
4. Créer des objets disponibles et indisponibles pour deux propriétaires. Vérifier que le dashboard affiche tous les objets du compte connecté, avec disponibilité et liens vers les bonnes fiches.
5. Ouvrir « Voir tous mes objets », parcourir toutes les pages et vérifier que les objets d’un autre propriétaire n’apparaissent pas.
6. Avec un compte sans réservation ni objet, vérifier les cinq zéros et le message d’inventaire vide.
7. Vérifier que le graphique reprend les quatre compteurs réels et affiche quatre barres nulles sans activité.
8. Vérifier l’ordre des sections : statistiques (cartes et graphique), objets possédés, rappels. Tester un rappel existant et son action de clôture.
9. Vérifier l’affichage responsive sur grand écran, tablette et mobile, ainsi que les focus clavier et le défilement horizontal des tableaux.
10. Simuler une erreur API et vérifier qu’elle affiche l’erreur globale, sans tableau de bord présenté comme valide avec des zéros. Vérifier le traitement existant du `401` et la suppression du cookie d’authentification.

---

**Résumé des choix techniques** : agrégations SQL distinctes par rôle, identité issue de `CurrentUser`, inventaire complet trié par date de publication, graphique instantané frontend sans dépendance, styles CSS responsives, routes personnelles protégées, aucune migration et conservation des rappels actuels.

**Point de vigilance** : l’affichage de tous les objets sur le dashboard remplace la limite de cinq mentionnée dans la demande initiale ; c’est la clarification la plus récente qui est retenue. Les tests devront vérifier l’inventaire complet, pas seulement un aperçu de cinq éléments.