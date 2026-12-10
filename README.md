
# Book World - Pipeline de données et API

## Table des matières

- 🪧 [À propos](#à-propos)
- 📦 [Prérequis](#prérequis)
- 🚀 [Installation](#installation)
- 🛠️ [Exécuter le pipeline](#exécuter-le-pipeline)
- 🧮 [Lancer API](#lancer-lapi)
- 🔐 [Authentification GitHub](#authentification-github)
- 📁 [Fichiers du projet](#fichiers-du-projet)
- 📚 [Documentation](#documentation)
- 🏷️ [Gestion des versions](#gestion-des-versions)



## À propos
**BookWorld** est une entreprise fictive spécialisée dans la vente de livres en ligne. Elle souhaite mieux piloter son activité à l'international, mais ses données sont dispersées entre plusieurs sources (CSV, base SQLite, site web, API de taux de change).

L'objectif du projet est de construire un pipeline de données permettant de :

- collecter les données depuis ces différentes sources ;
- produire un jeu de données final propre et cohérent des ventes par pays ;
- créer une base SQL finale exploitable (sans données personnelles, conformément au RGPD) ;
- exposer via une API un indicateur métier simple : les ventes agrégées par pays.



## Prérequis
1. Python 3.14.6
2. Deux fichiers à fournir, non versionnés dans le dépôt, à placer dans `raw_data/` :

```bookworld/
    └─── raw_data/
            ├── base_de_donnees_bookworld.csv           <-- ventes brutes
            └── bookworld_reference.db                  <-- référentiels métier (SQLite)
```

Les fichiers sont téléchargeables sur la page Notion du cours :
[CSV](https://app.notion.com/p/Bases-de-donn-es-ab60dbf5c2398279b16381f3105db66c?source=copy_link#bf10dbf5c2398248a8b3011dcc1caf62)
[Base SQLite](https://app.notion.com/p/Bases-de-donn-es-ab60dbf5c2398279b16381f3105db66c?source=copy_link#8040dbf5c2398285a1b881114ebfd252)



## Installation
1. Cloner le dépôt :

```bash
git clone https://github.com/matthieu-duportail/bookworld.git
cd bookworld
```

2. (Optionnel) Créer et activer un environnement virtuel :

```bash
python -m venv .venv
source .\.venv\Scripts\Activate.ps1
```


3. Installer les dépendances :

```bash
pip install -r requirements.txt
```


## Exécuter le pipeline
Depuis le dossier du projet :

```bash
python pipeline.py
```

Le pipeline extrait les 4 sources, nettoie et agrège les données, puis génère la base finale `processed_data/bookworld_final.db` contenant :
- les tables dimensionnelles :
    - `countries`
    - `channels`
    - `books`
    - `exchange_rate`
    - `vat_tax_reduced`
- la table factuelle :
    - `sales`
- les tables d'agrégations :
    - `sales_by_month`
    - `sales_by_channel`
    - `sales_by_country`
    - `sales_by_product_category_month`
    - `sales_by_book`
    - `sales_by_customer`



## Lancer l'API
La base `processed_data/bookworld_final.db` doit exister (voir *Exécuter le pipeline*).
Depuis le dossier du projet, avec l'environnement virtuel activé :

```bash
python api.py
```

L'API est alors disponible sur `http://127.0.0.1:5000`.

| Endpoint | Méthode | Token requis | Réponse |
| :--- | :---: | :---: | :--- |
| `/health` | GET | Non | `{"status": "ok"}` |
| `/sales-by-month` | GET | Oui | Ventes agrégées par mois (JSON) |
| `/sales-by-channel` | GET | Oui | Ventes agrégées par canaux de distribution (JSON) |
| `/sales-by-country` | GET | Oui | Ventes agrégées par pays (JSON) |
| `/sales-by-product-category-month` | GET | Oui | Ventes agrégées par catégorie (cf. fiche produit) et par mois (JSON) |
| `/sales-by-book` | GET | Oui | Ventes agrégées par livre selon son titre (JSON) |
| `/sales-by-customer` | GET | Oui | Ventes agrégées par acheteur (pseudonymisé) (JSON) |

### Authentification de l'API

Le token se place dans l'en-tête HTTP   `x-token`.
Une valeur à but de démonstration :     `motdepasse`.

Sans token (ou avec un mauvais token), l'API répond **401 Unauthorized**.

### Exemples d'appel

```bash
# Sans token : 401
curl http://127.0.0.1:5000/sales-by-channel

# Avec token : 200, ventes par pays
curl -H "x-token: motdepasse" http://127.0.0.1:5000/sales-by-country
```


## Authentification GitHub
*(À ne pas confondre avec le token de l'API décrit plus haut.)*

Pour envoyer le projet sur GitHub (commande `git push`), j'ai utilisé la **connexion par le navigateur** : au premier `git push`, le *Git Credential Manager* de Windows ouvre une page GitHub sur laquelle on s'identifie, puis mémorise l'accès.

Deux autres méthodes existent :

- **Token d'accès personnel** : créé dans GitHub (*Settings*, *Developer settings*, *Personal access tokens*), il se colle à la place du mot de passe lors du `git push` en HTTPS. Il est préférable de le limiter au seul dépôt concerné.
- **Clé SSH** : `ssh-keygen` génère une paire de clés, la clé publique est ajoutée dans GitHub (*Settings*, *SSH and GPG keys*), et `ssh -T git@github.com` teste la connexion.

Aucun token ni aucune clé n'est stocké dans le dépôt.


## Fichiers du projet
| Fichier / dossier | Rôle |
| :--- | :--- |
| `BookWorld_main.ipynb` | Notebook de développement et d'exploration du pipeline |
| `pipeline.py` | Script du pipeline : extraction, nettoyage, agrégation, création de la base finale |
| `api.py` | API REST Flask exposant les indicateurs de ventes |
| `queries.sql` | Requêtes SQL d'extraction depuis la base de référence |
| `schema_final.sql` | Structure et relations de la base de données finale (`bookworld_final_db`) |
| `requirements.txt` | Dépendances Python |
| `processed_data/` | Base finale produite par le pipeline |
| `raw_data/` | Fichiers sources à fournir (CSV et base SQLite) |
| `docs/` | Schémas et visuels |



## Documentation
Le détail des choix (sources, nettoyage, agrégation, RGPD, API, limites) est présenté dans le rapport final du projet.



## Gestion des versions
6.2.0