# Tests du frontend

Depuis le dossier `frontend`, installez les dépendances de test puis lancez :

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

Les tests remplacent le client API par un faux ; ils ne requièrent ni backend ni base de données.
