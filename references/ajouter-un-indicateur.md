# Ajouter un indicateur

1. **Le contrôler** : `controler_indicateur.py`. « À écarter » veut dire s'arrêter. « À regarder » veut dire comprendre avant de continuer.
2. **Table Communes** : une colonne de plus. Son identifiant devient le code. Cellule vide si le chiffre n'existe pas, **jamais zéro**.
3. **Table Indicateurs** : une ligne. `Code` = l'identifiant de la colonne. `Phrase` complète « Plus la montagne est haute, … ». Cocher « Plus c'est bas, plus la montagne est haute » si un petit chiffre est le problème.
4. **Table Seuils** : une ligne, avec la règle écrite en clair.
5. **Table Idées** (à chaque besoin son appui) : au moins un appui pour ce besoin.
6. **Table Constats** : deux lignes de même `Ordre`, « Besoin » et « Appui ».
7. **Table Sources** : le producteur, l'année, l'adresse.

La page se met à jour au rechargement.

## Les pièges
| Vérifier | Pourquoi |
|---|---|
| Le code est un code Insee | Un code postal couvre plusieurs communes |
| Le classement tient d'une année à l'autre | Sinon, une commune change de rang sans que rien n'ait changé |
| La somme retombe sur le total officiel | Une ligne en double fausse tout |
| Le rattachement est réel | Le collège ou la caserne de secteur n'est pas toujours le plus proche |
| Tous les producteurs sont là | Un réseau de transport oublié fait croire à un désert |
| Une projection a été essayée sur le passé | Sinon, elle ne vaut pas mieux qu'une impression |
