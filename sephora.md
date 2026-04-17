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

## 🎤 Guide de Présentation

Pour ta soutenance, explique les points suivants :
1. **Le choix de FastAPI :** Rapidité et validation automatique.
2. **Le CRUD :** Montre comment tu peux créer, lire, modifier et supprimer un produit.
3. **La gestion d'erreurs :** Montre que ton API renvoie une **404** si un ID est erroné.
4. **Le format JSON :** Explique que c'est le standard pour échanger des données.
