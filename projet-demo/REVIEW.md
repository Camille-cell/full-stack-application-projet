|Point de contrôle	|OK / KO	|Ce que j'ai corrigé|
|-------------------|-----------|--------|
|Les codes de statut correspondent à la spec (201, 404, 409)	|	ok | get list 422 validation error
response_model présent sur les 4 routes		
La validation date_fin > date_debut est bien dans le schéma Pydantic		
Le router n'accède pas au stockage de items		
Pas d'async def sans await		
Aucune dépendance ajoutée dans requirements.txt (ou justifiée)		
Les routes littérales sont déclarées avant les routes paramétrées		
Le code renvoie une réponse cohérente pour POST /reservations/999/annuler		