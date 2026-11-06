| Point de contrôle | OK / KO | Ce que j'ai corrigé |
|---|---|---|
| Aucun SQL ni requête SQLAlchemy dans le router |OK | |
| Aucune `HTTPException` dans le service (uniquement les exceptions métier) | OK| |
| Aucun `commit()` dans le repository |KO | Le commit a été supprimé pour être géré dans la session, seulement l'utilisation de flush()|
| `response_model` sur les 4 routes | OK | |
| Schéma de lecture construit depuis l'objet SQLAlchemy, sans champ interne | OK | |
| La requête de chevauchement couvre les cinq cas, y compris l'englobant | OK | |
| Pas de f-string dans une requête SQL | OK | |
| Pas de N+1 sur `GET /reservations` (si la relation `item` est chargée) | | La relation item n'est pas chargée|
| Migration relue, `downgrade()` testé | OK | |
| Aucune dépendance ajoutée sans justification | OK | |