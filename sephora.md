# 📚 Cours & Projet : Création d'une API REST avec FastAPI

Ce document est conçu pour t'apprendre les concepts fondamentaux du développement d'API tout en construisant ton application pour la boutique **Sephora**.

---

## 1. 🧠 Concepts de base (La Théorie)

Avant de coder, il est essentiel de comprendre le vocabulaire technique.

### Qu'est-ce qu'une API REST ?
REST (*Representational State Transfer*) est une architecture de communication. Une API REST permet à un client (ton navigateur, une application mobile) de communiquer avec un serveur en utilisant le protocole **HTTP**.

### Qu'est-ce que le CRUD ?
Le CRUD représente les quatre opérations de base pour gérer n'importe quelle donnée :
*   **C**reate (Créer) : Ajouter une nouvelle donnée.
*   **R**ead (Lire) : Consulter des données.
*   **U**pdate (Mettre à jour) : Modifier une donnée existante.
*   **D**elete (Supprimer) : Effacer une donnée.

### Les Méthodes HTTP
Dans une API REST, on utilise les méthodes HTTP pour indiquer l'action souhaitée :
*   **GET** : Pour récupérer des informations (Lire).
*   **POST** : Pour envoyer des données au serveur (Créer).
*   **PUT** : Pour remplacer une donnée existante (Modifier).
*   **DELETE** : Pour supprimer une donnée.

### Pourquoi FastAPI ?
C'est un framework Python moderne et très rapide. Il utilise les **Type Hints** de Python pour valider automatiquement que les données envoyées par l'utilisateur sont correctes (grâce à **Pydantic**).

---

## 2. 🧠 Définition du Scénario : "Sephora API"

Nous créons une API pour gérer l'inventaire d'une boutique de cosmétiques.
*   **Domaine :** Vente de parfums, soins et maquillage.
*   **Logique métier :** Un administrateur peut gérer les produits (ajouter, voir, modifier, supprimer).

---

## 3. 🗃️ Modélisation des Données

Nous manipulons une entité : le **Produit**.

### Attributs d'un Produit :
*   `id` : Identifiant unique (entier).
*   `name` : Nom du produit (ex: "J'adore").
*   `brand` : Marque (ex: "Dior").
*   `price` : Prix (ex: 105.0).
*   `category` : Catégorie (ex: "Parfums").
*   `in_stock` : Disponibilité (booléen : true/false).

---

## 4. 🔌 Design de l'API REST (Endpoints)

| Méthode | URL | Description | Succès |
| :--- | :--- | :--- | :--- |
| **GET** | `/products` | Liste tous les produits | 200 OK |
| **GET** | `/products/{id}` | Détail d'un produit spécifique | 200 OK |
| **POST** | `/products` | Ajouter un nouveau produit | 201 Created |
| **PUT** | `/products/{id}` | Modifier un produit | 200 OK |
| **DELETE** | `/products/{id}` | Supprimer un produit | 204 No Content |

---

## 5. 🧑‍💻 Structure du Projet

Le projet est divisé en deux fichiers principaux pour plus de clarté :

### 🔹 models.py (Les Schémas)
Utilise **Pydantic** pour définir la structure des données et les types (str, float, int).

### 🔹 main.py (L'Application)
Contient les "routes" et la logique de manipulation des données. Nous utilisons une liste `db_products` pour simuler une base de données en mémoire.

---

## 6. 🧪 Guide de Test de l'API

### Les codes de statut HTTP utilisés :
*   **200 OK** : La requête a réussi.
*   **201 Created** : Le produit a été créé avec succès.
*   **204 No Content** : Suppression réussie (pas de contenu à renvoyer).
*   **404 Not Found** : L'identifiant (ID) demandé n'existe pas.
*   **422 Unprocessable Entity** : Erreur de format (ex: envoyer du texte à la place d'un prix).

### Test avec l'interface Interactive (Swagger) :
1. Lance le serveur : `uvicorn main:app --reload`
2. Va sur : `http://127.0.0.1:8000/docs`
3. Clique sur un bouton (ex: GET), puis sur **"Try it out"** et **"Execute"**.

---

## 🗂️ Instructions de Configuration (Setup)

1. **Environnement virtuel :**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Installation :**
   ```bash
   pip install fastapi uvicorn
   ```

3. **Lancement :**
   ```bash
   uvicorn main:app --reload
   ```


---

## 🟢 PARTIE 2 : Passage à une Base de Données (SQLite)

### 1. Pourquoi l'état actuel n'est pas viable en "Production" ?

#### Qu'est-ce que la "Production" ?
La **Production**, c'est l'environnement réel où ton application est utilisée par de vrais clients (ex: le vrai site sephora.fr). À l'inverse, le **Développement** est ton ordinateur personnel où tu fais tes tests.

#### Le problème de la "Mémoire Vive" (RAM)
Actuellement, nos produits sont stockés dans une liste Python (`db_products`). 
*   **Volatilité :** Si tu arrêtes le serveur ou si ton ordinateur redémarre, **toutes les données sont effacées**. Pour une boutique, perdre ses produits ou ses commandes à chaque redémarrage est inacceptable.
*   **Partage des données :** Si tu lances plusieurs instances de ton API pour gérer des milliers de clients, chaque instance aura sa propre liste différente.

### 2. Pourquoi ajouter une Database ?

Une base de données (comme **SQLite**) écrit les données sur le **disque dur** dans un fichier permanent.
*   **Persistance :** Les données survivent au redémarrage du serveur.
*   **Intégrité :** Elle garantit que les données sont cohérentes (ex: on ne peut pas supprimer un produit s'il est dans une commande).
*   **Langage SQL :** Elle utilise le SQL (*Structured Query Language*) pour manipuler les données de manière très efficace.

#### Quelques exemples de requêtes SQL :
*   **Lire tout :** `SELECT * FROM products;`
*   **Chercher un produit cher :** `SELECT * FROM products WHERE price > 100;`
*   **Ajouter un produit :** `INSERT INTO products (name, price) VALUES ('Gloss', 15.0);`


---

## 🚀 PARTIE 3 : Guide Complet pour tester le CRUD

Il existe plusieurs façons d'interagir avec ton API. Voici comment réaliser les opérations de base avec différents outils.

### 1. Via l'interface Interactive (Swagger UI)
C'est la méthode la plus simple pour tester visuellement.
*   **Accès :** Ouvre `http://127.0.0.1:8000/docs` dans ton navigateur.
*   **Action :** Clique sur une route (ex: `POST /products`), puis sur **"Try it out"**.
*   **Modification :** Modifie le corps du JSON dans la zone de texte.
*   **Exécution :** Clique sur le bouton bleu **"Execute"**.

---

### 2. Via la ligne de commande (Curl)
C'est l'outil standard des développeurs backend pour tester rapidement.

*   **Lister les produits (GET) :**
    ```bash
    curl -X GET http://127.0.0.1:8000/products
    ```

*   **Ajouter un produit (POST) :**
    ```bash
    curl -X POST http://127.0.0.1:8000/products \
         -H "Content-Type: application/json" \
         -d '{"name": "Eyeliner", "brand": "Sephora", "price": 14.50, "category": "Maquillage"}'
    ```

*   **Supprimer un produit (DELETE) :**
    ```bash
    curl -X DELETE http://127.0.0.1:8000/products/1
    ```

---

### 3. De manière programmatique (Script Python)
Voici comment une application externe (comme un site web ou une application mobile) utiliserait ton API.

```python
import requests

BASE_URL = "http://127.0.0.1:8000"

# 1. Créer un produit
new_item = {
    "name": "Nuit de l'Homme",
    "brand": "YSL",
    "price": 85.0,
    "category": "Parfums"
}
response = requests.post(f"{BASE_URL}/products", json=new_item)
print(f"Produit créé : {response.json()}")

# 2. Récupérer la liste
all_products = requests.get(f"{BASE_URL}/products").json()
print(f"Il y a {len(all_products)} produits dans la boutique.")
```

---

### 4. Directement dans la Base de Données (SQL)
Si tu veux vérifier ce qui est réellement écrit sur le disque dur, tu peux utiliser un client SQLite ou exécuter ces commandes SQL.

*   **Afficher tous les produits :**
    ```sql
    SELECT * FROM products;
    ```

*   **Compter les produits par catégorie :**
    ```sql
    SELECT category, COUNT(*) FROM products GROUP BY category;
    ```

*   **Mettre à jour le prix de tous les produits d'une marque :**
    ```sql
    UPDATE products SET price = price * 1.1 WHERE brand = 'Dior';
    ```


---

## 🔍 ANALYSE TECHNIQUE : Ce qui a changé dans le code (v1 vs v2)

Lors du passage à la base de données, nous avons dû modifier la structure profonde du code. Voici l'explication détaillée fichier par fichier.

### 1. 📂 database.py (Le nouveau venu)
Ce fichier est le "cerveau" de la connexion.
*   **Engine (Le moteur) :** C'est lui qui sait comment parler à SQLite.
*   **SessionLocal :** C'est une "usine" à connexions. Chaque fois qu'on veut faire une action (lire/écrire), on demande une nouvelle session.
*   **Base :** C'est la classe mère. Toutes nos tables SQL doivent en hériter pour être reconnues par SQLAlchemy.
*   **get_db() :** C'est une fonction de type "dépendance". Elle ouvre une connexion quand une requête arrive et **la ferme automatiquement** quand la requête est terminée (très important pour ne pas saturer la base).

### 2. 📂 models.py (La double identité)
Dans la V1, nous n'avions que des classes **Pydantic**. Dans la V2, nous avons deux types de modèles :

*   **Le Modèle SQLAlchemy (`ProductDB`) :** Il définit la structure de la table dans SQLite (`__tablename__ = "products"`). C'est ici qu'on définit les colonnes (`Column`), les types SQL (`Integer`, `String`) et la clé primaire (`primary_key=True`).
*   **Les Schémas Pydantic (`Product`, `ProductCreate`) :** Ils servent toujours à valider les données envoyées par l'utilisateur. 
    *   *Nouveauté :* La classe `Config` avec `from_attributes = True`. Elle permet à FastAPI de convertir automatiquement un objet de la base de données (SQLAlchemy) en un objet JSON (Pydantic).

### 3. 📂 main.py (La logique métier)
C'est ici que les changements sont les plus visibles.

| Action | Version 1 (Liste Python) | Version 2 (SQLAlchemy) |
| :--- | :--- | :--- |
| **Accès aux données** | Utilise la liste globale `db_products`. | Utilise `db: Session = Depends(get_db)`. |
| **Lire tout** | `return db_products` | `db.query(models.ProductDB).all()` |
| **Chercher un ID** | Une boucle `next(...)` sur la liste. | `.filter(models.ProductDB.id == product_id).first()` |
| **Créer** | `db_products.append(item)` | `db.add(item)` puis `db.commit()` |
| **Sauvegarder** | Automatique (en mémoire). | **Obligatoire** : `db.commit()` pour écrire sur le disque. |

#### Pourquoi le `db.commit()` et `db.refresh()` ?
*   **Commit :** En SQL, tant que tu ne fais pas "commit", tes changements sont temporaires (en attente). Le commit valide l'écriture définitive sur le disque dur.
*   **Refresh :** Après avoir créé un produit, c'est la base de données qui décide de son ID (auto-incrément). `refresh` permet de récupérer cet ID généré pour le renvoyer à l'utilisateur.

---
