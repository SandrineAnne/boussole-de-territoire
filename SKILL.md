---
name: boussole-de-territoire
description: Fabrique la Boussole d'une intercommunalité ou d'un petit département dans Grist - relief des besoins, points d'appui, fils rouges, croisements, carnet - à partir de données publiques par commune. À utiliser pour préparer un projet de territoire, un diagnostic (analyse des besoins sociaux, convention territoriale globale, contrat local de santé) ou des politiques publiques locales, croiser des besoins par commune, adapter ou enrichir une Boussole existante, ou vérifier qu'un indicateur communal est fiable.
---

# Boussole de territoire

Livrer une base Grist où chaque besoin a son point d'appui, et chaque proposition reste à débattre.

## Les règles

1. **Un besoin ne va jamais sans son point d'appui.** Ne pas ajouter de constat négatif seul.
2. **Repérer, pas classer.** Un seuil simple, le même partout, écrit en clair. Pas de note, pas de palmarès de communes.
3. **Le script calcule, une personne écrit.** Les phrases fabriquées sont des brouillons : les faire relire une par une par quelqu'un qui connaît le territoire.
4. **Aucune donnée de personne.** Refuser tout fichier où une ligne est un habitant, un élève, un bénéficiaire ou un agent. Une donnée interne n'entre qu'en total, sans case de moins de onze personnes, avec l'avis du délégué à la protection des données.
5. **Un outil partagé.** Le même pour tous les élus et tous les services. Pas de texte qui vante ou juge une action passée ; pas de document politique.
6. **Dire ce qui a été vérifié et ce qui ne l'a pas été.**

## Le chemin

### 1. Cadrer, en trois questions
Une à la fois, avec une proposition : quel territoire ? qui s'en servira, et pour préparer quoi ? où vivra la base (Grist en ligne ou dans l'organisation) ?

### 2. Préparer les données
Fichier `abs-XX-nom.html` du département, téléchargé dans l'outil « Analyse des besoins sociaux » (adresse dans `README.md`). Puis, depuis `outil/` :
```
python3 preparer_territoire.py abs-XX-nom.html --interco "nom" --lieu "le …" --du "du …"
```
Lire ce qui s'affiche : communes sans contour, chiffres manquants.

### 3. Fabriquer
```
python3 fabriquer_base.py nom.json
```
Deux fichiers : un aperçu `.html`, une base `.grist`. Traiter chaque ligne « À regarder » : un seuil qui retient presque toutes les communes, ou aucune, est à changer dans `modele.json` (`references/seuils-et-phrases.md`), puis relancer.

### 4. Relire avec la personne
Ouvrir l'aperçu. Pour chaque constat : est-ce vrai ici ? la commune citée est-elle un bon exemple ? la proposition a-t-elle un sens localement ? Corriger dans la table « Constats ».

### 5. Installer
Importer le `.grist` (`references/installer.md`). Vérifier dans le vrai Grist, avec un compte ordinaire : l'accueil, un portrait, « Garder dans le carnet ».

### 6. Enrichir, si on le demande
Un indicateur de plus : `references/ajouter-un-indicateur.md`. **Toujours** passer d'abord par `controler_indicateur.py`.

## Ce que contient le dossier

| Dossier | Contenu |
|---|---|
| `outil/` | Scripts, `modele.json` (indicateurs, seuils, phrases, fils), page assemblée, base vide |
| `moteur/` | Le code de la page, en morceaux lisibles ; `assembler.py` les réunit |
| `exemples/` | Deux territoires inventés, au format attendu |
| `bases/`, `demo/` | Les mêmes, prêts à importer dans Grist ou à ouvrir dans un navigateur ; `outil/refaire_exemples.py` les refait |
| `references/` | Seuils et phrases, indicateur de plus, installation, contrôles |
| `tests/` | À relancer après toute modification du code |
