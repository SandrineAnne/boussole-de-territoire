# Installer dans Grist

1. Dans Grist, « Ajouter », « Importer un document », choisir le fichier `.grist`.
2. Ouvrir la page « Boussole ». Si elle demande l'accès au document, choisir « Accès complet » : elle lit les tables et écrit dans le carnet.
3. Donner les droits : lecture pour la plupart, écriture pour ceux qui tiennent le carnet et relisent les phrases. En lecture seule, tout s'affiche mais rien ne se garde.

**La page reste vide ?** La base demande une version récente de Grist, avec les composants « Widget Creator ». Sur une version plus ancienne : ajouter une vue personnalisée « Custom widget builder », y coller le contenu de `outil/boussole.html`, et donner l'accès complet.

**Mettre à jour la page** après une modification du code : `python3 outil/assembler.py`, puis coller `outil/boussole.html` à la place de l'ancien code. Si l'outil utilisé limite la taille à 64 Ko : `node outil/compacter.js outil/boussole.html boussole.compact.html`.

**Refaire les chiffres** sans perdre les phrases relues ni le carnet : fabriquer une nouvelle base, puis recopier seulement la table Communes. Relire ensuite les constats dont les nombres ont changé.
