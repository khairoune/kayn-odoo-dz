# Journal des décisions — kayn-odoo-dz

## 2026-11-26
- **Odoo 20 uniquement** pour le développement (Docker), au lieu de 19 : premier sur le créneau
  « modules algériens Odoo 20 », support plus long. Une copie 19 pourra être faite à la demande.
- **Écrire nos propres modules**, s'inspirer seulement des idées des anciens modules DZ.
- **DZ Base gratuit (LGPL-3)** pour la visibilité ; Compta DZ et Paie DZ payants (licence à définir).
- **69 wilayas** (loi n° 26-06, JO n° 25 de 2026) : 59 Aflou, 60 Barika, 61 El Kantara, 62 Bir El Ater,
  63 El Aricha, 64 Ksar Chellala, 65 Aïn Oussera, 66 Messaad, 67 Ksar El Boukhari, 68 Bou Saâda,
  69 El Abiodh Sidi Cheikh (numérotation selon algerie-eco.com, juin 2026 — à recouper avec le JO).
- Le **NIF** utilise le champ standard « N° TVA » renommé « NIF » pour l'Algérie (comme les autres
  localisations Odoo) ; NIS, RC, AI, NIN passent par le système natif `additional_identifiers` d'Odoo 20.
- Formats V1 (à valider par un comptable) : NIF 15 ou 20 chiffres ; NIS 15 ; AI 11 ; NIN 18 ;
  RC = chiffres, majuscules, « / » et « - », 6 à 25 caractères, mis en majuscules automatiquement.
- **Communes non livrées en V1** : les listes disponibles sont à 58 wilayas ; on ne livre pas de données
  fausses (règle qualité des données).
- Wilaya obligatoire pour une adresse algérienne ; création de wilaya bloquée depuis une fiche contact.
- **Deux dépôts GitHub** : `kayn-odoo-dz` **public** (modules gratuits, sans clé) et `kayn-odoo-dz-pro`
  **privé** (Compta DZ, Paie DZ…). Accès client au dépôt pro par **Deploy key en lecture seule, une clé par
  client** (révocable individuellement) ; le compte GitHub d'Amine n'est jamais connecté chez un client.
- Installation chez Amine : Git for Windows installé (2.56.1) ; mise à jour = `git pull` + `docker compose restart`
  + « Mettre à niveau » dans Odoo.

## 2026-11-26 (Support KAYN)
- Module gratuit **`kayn_support`** pour signaler un bug avec un rapport technique complet (.zip) envoyé à KAYN :
  plus de captures floues ni d'erreurs recopiées à la main.
- Installé automatiquement chez tous les clients : `kayn_dz_base` en dépend.
- Erreurs serveur stockées en base via l'option standard Odoo `log_db = %d` (pas de code maison de journalisation),
  conservées 30 jours.
- Le rapport n'est **pas** envoyé automatiquement sur Internet : l'utilisateur télécharge le .zip et l'envoie
  (confidentialité des données du client, pas de dépendance réseau).
- Mots de passe, jetons et clés masqués dans le rapport.

## 2026-11-26 (Vitrine Odoo Apps)
- Page vitrine `kayn_dz_base/static/description/index.html` rédigée **en anglais** (règle Odoo Apps), HTML statique sans JS.
- Avant publication : icône KAYN (`static/description/icon.png`), captures d'écran, et publier aussi `kayn_support` (dépendance).
- Icône `kayn_dz_base` : même style que `kayn_support` (carré arrondi 256 px, « DZ » blanc, « KAYN » jaune) en vert Algérie avec trait rouge.
- Page vitrine `kayn_support` en anglais (bleu KAYN).
- Branche **`20.0`** créée (copie de `main`) : c'est la branche à enregistrer sur l'Odoo Apps Store. Règle : on développe sur `main`, puis on met `20.0` à jour après recette.
