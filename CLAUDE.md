# CLAUDE.md — kayn-odoo-dz

## Contexte
Dépôt des modules algériens d'Odoo développés par **KAYN Services** (Amine, Oran).
Objectif : devenir intégrateur Odoo et être le premier à proposer des modules algériens
complets pour **Odoo 20** (Community et Enterprise).
Amine n'est pas développeur : Claude écrit, teste et explique ; Amine teste sur son PC et valide.

## Environnement d'Amine
- Windows 11 en anglais, Docker Desktop + WSL 2.
- Dossier `C:\odoo-docker` avec `docker-compose.yml` (image `odoo:20` + `postgres:16`), port 8069.
- Ce dépôt est cloné dans `C:\odoo-docker\kayn-odoo-dz` et monté directement sur `/mnt/extra-addons`
  (`./kayn-odoo-dz:/mnt/extra-addons` dans docker-compose.yml). L'ancien dossier `addons` n'est plus utilisé.
- Git for Windows 2.56.1 installé.
- Base de test : `kayn_dev` (avec données de démo, devise USD bloquée par la démo).
  Une base `kayn_dz` sans démo, en DZD, est prévue pour les tests réels.

## Dépôts
- `khairoune/kayn-odoo-dz` — **public**, modules gratuits (ce dépôt). Pas de clé pour cloner.
- `khairoune/kayn-odoo-dz-pro` — **privé**, modules payants (Compta DZ, Paie DZ…).
  Accès client par **Deploy key en lecture seule, une clé par client** (nom `Client-Ville-AAAA-MM`),
  révoquée en fin de contrat. Le compte GitHub d'Amine n'est jamais connecté chez un client.
- Ce dépôt étant public : **jamais** de secret, de donnée client ou d'information sensible.

## Architecture
- `kayn_dz_base/` — données de base Algérie (V1, licence LGPL-3, gratuit) :
  - 69 wilayas (`res.country.state`, codes `01`…`69`, nom FR + champ `l10n_dz_name_ar`) ;
  - champ « N° TVA » renommé **NIF** pour l'Algérie (`res.country.vat_label`) + contrôle `check_vat_dz` ;
  - identifiants via le système natif Odoo 20 `additional_identifiers` : `DZ_NIS`, `DZ_RC`, `DZ_AI`, `DZ_NIN` ;
  - forme juridique (`l10n_dz_legal_form`, liste fermée) ;
  - wilaya obligatoire pour les adresses en Algérie, création de wilaya interdite depuis une fiche.
- À venir : `kayn_dz_account` (Compta DZ, payant), `kayn_dz_payroll` (Paie DZ, payant).
- La localisation officielle `l10n_dz` (plan comptable SCF, TVA 19 %/9 %) existe déjà dans Odoo 20 :
  Compta DZ doit **s'appuyer dessus**, pas la refaire.

## Règles à ne jamais enfreindre
- **Recette obligatoire avant de dire « c'est prêt »** : base neuve comme chez Amine (Algérie, DZD, sans démo,
  installation via Apps) ; ouvrir chaque menu, cliquer chaque « Nouveau » et chaque bouton ; parcours complet
  (création → calcul → validation → comptabilisation → annulation → PDF) ; tester en admin **et** en utilisateur
  non-admin ; vérifier les montants à la main ; tous les tests verts. Rien n'est livré sans cette recette.
- Aucun secret (mot de passe, clé, master password) dans le dépôt.
- Écrire notre propre code. Ne jamais copier du code sous licence OPL (modules payants).
  Code LGPL réutilisable avec mention de l'auteur ; code AGPL = notre module devient AGPL.
- Qualité des données : listes fermées plutôt que texte libre, contrôles de saisie.
- Tableaux : tri, filtre, recherche, colonnes affichables/masquables (`optional="show/hide"`).
- Avant chaque livraison : installer le module sur un vrai Odoo 20 + lancer les tests
  (`--test-tags=/kayn_dz_base`) + vérifier les écrans.
- Pas de push GitHub sans l'accord d'Amine.
- Paie et comptabilité : jamais en production sans validation d'un expert-comptable.

## Procédures
Tester (depuis un clone d'Odoo 20) :
```
python3 odoo-bin -d dztest --addons-path=addons,<chemin>/kayn-odoo-dz \
  -i kayn_dz_base --test-tags=/kayn_dz_base --stop-after-init --without-demo=all
```
Mettre à jour chez Amine (PowerShell) :
```
cd C:\odoo-docker\kayn-odoo-dz
git pull
docker compose restart
```
puis Odoo (mode développeur) → Apps → « Mettre à jour la liste des Apps » si nouveau module →
chercher « KAYN » → Activer (nouveau) ou ⋮ → Mettre à niveau (nouvelle version).

## État
- V1.0 de `kayn_dz_base` : terminée, 4 tests OK, installée et vérifiée à l'écran sur Odoo 20 (26/11/2026).

## Reste à faire
- Faire confirmer par un comptable les longueurs NIF (15/20), NIS (15), AI (11), NIN (18) et le format RC.
- Communes (1 541) rattachées aux 69 wilayas : attendre une liste fiable issue du JO n° 25 de 2026.
- Traduction arabe de l'interface (fichier `i18n/ar.po`).
- Icône propre KAYN du module.
- Afficher NIS / RC / AI sur les factures PDF (module Compta DZ).
