# Etape 6. Compose à trois service et migrations au démarage
## Questions : 
1. Que se passe-t-il au deuxième docker compose up, quand la base est déjà à jour ?
Si la base est déjà à jour, alembic ne réapplique rien. alembic upgrade head est idempotent.
2. Si une migration échoue, que voit-on dans docker compose ps et dans les logs ? Le backend démarre-t-il quand même ?
Cela dépend de la stratégie utilisée. Avec un entrypoint.sh, les logs affichent l'erreur Alembic, le conteneur backend s'arrête, docker compose ps montre généralement le conteneur en Exited ou en redémarrage selon la politique de restart, Uviorn ne démarre pas, donc l'API est indisponible.
Avec un service migrate séparé, c'est le service migrate qui échoue, tandis que le backend peut rester arrêté si on le fait dépendre de la réussite des migrations.
3. En production, que se passerait-il si trois instances du backend démarraient en même temps sur une base pas encore migrée ? (Inutile de le tester en local : le port 8000 publié empêche de lancer plusieurs instances.)
Les risques sont qu'une instance applique la migration avec succès mais que les autres rencontrent des conflits ou échouent en démarrage.
4. Votre backend tourne en --reload pendant le développement : votre option fonctionne-t-elle toujours ?
- Avec entrypoint.sh, la migration est exécutée une seule fois au démarrage du conteneur. Ensuite, uvicorn --reload redémarre uniquement le processus Python lorsque le code change ; il ne relance pas le script d'entrée.
- Avec un service migrate, le backend continue également de fonctionner avec --reload, mais les migrations ne sont exécutées qu'au lancement explicite du service ou au docker compose up selon la configuration.

## Choix de l'option

J'ai choisi l'option service migrate car elle exécute les migrations une seule fois avant le démarrage de l'application, évite les conflits lorsque plusieurs instances démarrent simultanément