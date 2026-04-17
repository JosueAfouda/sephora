from fastapi import FastAPI, HTTPException, status, Depends
from sqlalchemy.orm import Session
from typing import List

import models
from database import engine, get_db

# Création des tables dans la base de données au démarrage
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sephora API (v2 avec SQLite)",
    description="Gestion d'inventaire avec persistance des données"
)

@app.get("/", tags=["Accueil"])
def read_root():
    return {"message": "Bienvenue sur l'API Sephora avec Database !"}

# --- RÉCUPÉRER TOUS LES PRODUITS ---
@app.get("/products", response_model=List[models.Product], tags=["Catalogue"])
def get_products(db: Session = Depends(get_db)):
    """Lit tous les produits depuis la table SQL."""
    return db.query(models.ProductDB).all()

# --- RÉCUPÉRER UN PRODUIT ---
@app.get("/products/{product_id}", response_model=models.Product, tags=["Catalogue"])
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(models.ProductDB).filter(models.ProductDB.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    return product

# --- CRÉER UN PRODUIT ---
@app.post("/products", response_model=models.Product, status_code=status.HTTP_201_CREATED, tags=["Catalogue"])
def create_product(product: models.ProductCreate, db: Session = Depends(get_db)):
    # On crée une instance du modèle SQL
    db_product = models.ProductDB(**product.model_dump())
    
    # On l'ajoute et on valide (commit)
    db.add(db_product)
    db.commit()
    db.refresh(db_product) # Récupère l'ID généré par la base
    return db_product

# --- MODIFIER UN PRODUIT ---
@app.put("/products/{product_id}", response_model=models.Product, tags=["Catalogue"])
def update_product(product_id: int, product_update: models.ProductCreate, db: Session = Depends(get_db)):
    db_product = db.query(models.ProductDB).filter(models.ProductDB.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    
    # Mise à jour des champs
    for key, value in product_update.model_dump().items():
        setattr(db_product, key, value)
    
    db.commit()
    db.refresh(db_product)
    return db_product

# --- SUPPRIMER UN PRODUIT ---
@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Catalogue"])
def delete_product(product_id: int, db: Session = Depends(get_db)):
    db_product = db.query(models.ProductDB).filter(models.ProductDB.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    
    db.delete(db_product)
    db.commit()
    return None
