# Cas de chevauchement des réservations

1. la nouvelle réservation commence avant la fin de la reservation existante - code attendu 409 - résultat code 409
2. la nouvelle réservation finit après le début de la réservation existante - code attendu 409 - résultat code 409
3. la nouvelle reservation est inclue dans la reservation existante - code attendu 409 - résultat code 409
4. la nouvelle réservation englobe la réservation existante - code attendu 409 - résultat code 409
5. les réservations ont le même créneau - code attendu 409 - résultat code 409
6. cas jointif - code attendu 201 - résultat code 201

Les résultats obtenus sont bien ceux attendus