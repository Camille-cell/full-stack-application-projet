Sans indexation :
- Type de Noeud : Seq San
- Temps d'execution : 29.718 ms

Avec indexation : 
- Type de Noeud : Index Scan
- Temps d'execution : 0.224 ms

Avec LIKE :
- Type de Noeud : Seq San
- Temps d'execution : 41.582 ms

LIKE '%123456' n'exploite pas efficacement l'index B-tree sur titre, car le joker en tête empêche de déterminer une plage de valeurs à rechercher dans l'ordre de l'index.

BONUS LIKE '123456%': 
- Type de Noeud : Seq San
- Temps d'execution : 33.105 ms
Ici, le début de la chaîne est connu. Un B-tree peut donc potentiellement être utilisé pour rechercher une plage commençant par Item de test 123456.

disponible = TRUE :
- Type de Noeud : Seq San
- Temps d'execution : 60.203 ms

disponible = FALSE :
- Type de Noeud : Seq San
- Temps d'execution : 0.312 ms

L'index sur disponible est surtout utile pour la valeur rare : lorsqu'une grande majorité des lignes est TRUE, PostgreSQL peut préférer un parcours séquentiel pour TRUE, tandis que l'index est intéressant pour FALSE si cette valeur est minoritaire.