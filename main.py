from fastapi import FastAPI, HTTPException, status
from typing import List
from models import Product, ProductCreate

# Initialisation de l'application FastAPI
app = FastAPI(
    title="Sephora API",
    description="API REST pédagogique pour la gestion d'un catalogue de cosmétiques",
    version="1.0.0"
)

# Base de données simulée (en mémoire)
# En production, on utiliserait une vraie base de données comme PostgreSQL ou SQLite
db_products = [
    {
        "id": 1, 
        "name": "J'adore Eau de Parfum", 
        "brand": "Dior", 
        "price": 105.0, 
        "category": "Parfums", 
        "in_stock": True
    },
    {
        "id": 2, 
        "name": "Mascara Size Up", 
        "brand": "Sephora Collection", 
        "price": 12.99, 
        "category": "Maquillage", 
        "in_stock": True
    }
]

@app.get("/", tags=["Accueil"])
def read_root():
    """Message d'accueil de l'API."""
    return {
        "message": "Bienvenue sur l'API Sephora",
        "docs": "Rendez-vous sur /docs pour tester l'API interactivement"
    }

# --- LIRE TOUS LES PRODUITS (READ ALL) ---
@app.get("/products", response_model=List[Product], status_code=status.HTTP_200_OK, tags=["Catalogue"])
def get_all_products():
    """Récupère la liste de tous les produits disponibles."""
    return db_products

# --- LIRE UN PRODUIT (READ ONE) ---
@app.get("/products/{product_id}", response_model=Product, tags=["Catalogue"])
def get_product(product_id: int):
    """Récupère les détails d'un produit par son identifiant unique."""
    product = next((p for p in db_products if p["id"] == product_id), None)
    if not product:
        # Renvoie une erreur 404 si l'ID n'existe pas
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Produit avec l'ID {product_id} non trouvé."
        )
    return product

# --- CRÉER UN PRODUIT (CREATE) ---
@app.post("/products", response_model=Product, status_code=status.HTTP_201_CREATED, tags=["Catalogue"])
def create_product(product_data: ProductCreate):
    """Ajoute un nouveau produit au catalogue."""
    # Génération d'un nouvel ID (le plus grand ID + 1)
    new_id = max([p["id"] for p in db_products]) + 1 if db_products else 1
    
    # Transformation de l'objet Pydantic en dictionnaire Python
    new_product = product_data.model_dump()
    new_product["id"] = new_id
    
    db_products.append(new_product)
    return new_product

# --- MODIFIER UN PRODUIT (UPDATE) ---
@app.put("/products/{product_id}", response_model=Product, tags=["Catalogue"])
def update_product(product_id: int, product_update: ProductCreate):
    """Met à jour les informations d'un produit existant."""
    for index, p in enumerate(db_products):
        if p["id"] == product_id:
            # Création du dictionnaire mis à jour en gardant l'ID original
            updated_item = product_update.model_dump()
            updated_item["id"] = product_id
            db_products[index] = updated_item
            return updated_item
            
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, 
        detail="Modification impossible : le produit n'existe pas."
    )

# --- SUPPRIMER UN PRODUIT (DELETE) ---
@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Catalogue"])
def delete_product(product_id: int):
    """Supprime un produit du catalogue."""
    global db_products
    initial_length = len(db_products)
    
    # On filtre la liste pour exclure le produit à supprimer
    db_products = [p for p in db_products if p["id"] != product_id]
    
    if len(db_products) == initial_length:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Suppression impossible : le produit n'existe pas."
        )
    
    # Le code 204 No Content ne renvoie pas de corps de réponse
    return None
