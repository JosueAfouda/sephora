# 📚 Projet Sephora API

Ce projet est une API REST développée avec **FastAPI** permettant de gérer l'inventaire d'une boutique de cosmétiques (Sephora). Elle utilise **SQLAlchemy** pour la persistance des données dans une base de données **SQLite**.

## 🚀 Vue d'ensemble du Projet

- **Technologies :** Python, FastAPI, SQLAlchemy, Pydantic, SQLite.
- **Architecture :**
  - `main.py` : Point d'entrée de l'application, contient les routes (endpoints) et la logique métier.
  - `models.py` : Définit à la fois les modèles de base de données (SQLAlchemy) et les schémas de validation (Pydantic).
  - `database.py` : Configuration de la connexion à la base de données SQLite.
  - `sephora.db` : Fichier de base de données SQLite (généré automatiquement).
  - `sephora.md` : Guide complet et cours théorique associé au projet.

## 🛠️ Installation et Lancement

### 1. Configuration de l'environnement
Il est recommandé d'utiliser un environnement virtuel :
```bash
python3 -m venv .venv
source .venv/bin/activate  # Sur Linux/macOS
```

### 2. Installation des dépendances
```bash
pip install -r requirements.txt
```
*Note : Si le fichier `requirements.txt` est manquant, installez directement :* `pip install fastapi uvicorn sqlalchemy`

### 3. Lancement du serveur
```bash
uvicorn main:app --reload
```

### 4. Accès à la documentation
Une fois le serveur lancé, accédez à l'interface interactive Swagger UI pour tester les endpoints :
👉 [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## 🔌 Endpoints de l'API

L'API implémente un CRUD complet sur la ressource **Produit** :

| Méthode | URL | Description |
| :--- | :--- | :--- |
| **GET** | `/products` | Liste tous les produits. |
| **GET** | `/products/{id}` | Récupère un produit par son ID. |
| **POST** | `/products` | Ajoute un nouveau produit. |
| **PUT** | `/products/{id}` | Modifie un produit existant. |
| **DELETE** | `/products/{id}` | Supprime un produit. |

## ⚖️ Conventions de Développement

- **Modélisation :**
  - Les modèles SQLAlchemy (ex: `ProductDB`) sont utilisés pour l'interaction avec la base de données.
  - Les schémas Pydantic (ex: `Product`, `ProductCreate`) sont utilisés pour la validation des données entrantes et sortantes.
- **Gestion de la Base de Données :**
  - Utilisation de `SessionLocal` via une dépendance FastAPI `get_db` pour assurer la fermeture automatique des connexions.
  - Les tables sont créées automatiquement au démarrage via `models.Base.metadata.create_all(bind=engine)` dans `main.py`.
- **Codes de Statut HTTP :**
  - `200 OK` : Succès standard.
  - `201 Created` : Création réussie.
  - `204 No Content` : Suppression réussie.
  - `404 Not Found` : Ressource inexistante.
