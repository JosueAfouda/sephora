import asyncio
from fastapi import FastAPI, HTTPException, status, Depends
from sqlalchemy.orm import Session
from typing import List

import models
from database import engine, get_db
import resilience # Import de notre nouveau module

import random
from fastapi import HTTPException

# Création des tables dans la base de données au démarrage
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sephora API (v3 Resilience)",
    description="Gestion d'inventaire avec mécanismes de résilience (Retry, Timeout, Fallback)"
)


# Service externe simulé
async def call_external_stock_service(product_id: int):
    """
    Simule un service externe de stock :
    parfois lent / parfois indisponible
    """
    await asyncio.sleep(3)  # volontairement lent

    return {
        "product_id": product_id,
        "stock": 12,
        "status": "success"
    }
    
    
async def get_stock_with_timeout_and_fallback(product_id: int):
    """
    Vérifie le stock avec Timeout + Fallback
    """
    try:
        return await asyncio.wait_for(
            call_external_stock_service(product_id),
            timeout=2.0  # plus court que sleep(3)
        )

    except asyncio.TimeoutError:
        print("🛑 TIMEOUT : service stock trop lent")

        # FALLBACK : on évite de bloquer la boutique
        return {
            "product_id": product_id,
            "stock": 0,
            "status": "fallback_timeout"
        }

    except Exception as e:
        print(f"🛑 ERREUR : {e}")

        return {
            "product_id": product_id,
            "stock": 0,
            "status": "fallback_error"
        }

# --- SERVICES RÉSILIENTS ---

@resilience.retry_async(max_retries=3, delay=1.0)
async def get_loyalty_with_retry(user_id: int):
    """Appelle le service externe avec un mécanisme de Retry."""
    return await resilience.call_external_loyalty_service(user_id)

async def get_loyalty_with_timeout_and_fallback(user_id: int):
    """
    Appelle le service avec un Timeout strict et une solution de repli (Fallback).
    """
    try:
        # TIMEOUT : On n'attend pas plus de 2 secondes
        return await asyncio.wait_for(
            get_loyalty_with_retry(user_id), 
            timeout=2.0
        )
    except asyncio.TimeoutError:
        print("🛑 TIMEOUT : Le service est trop lent.")
        # FALLBACK : On renvoie une valeur par défaut au lieu d'une erreur
        return {"user_id": user_id, "points": 0, "status": "fallback_timeout"}
    except Exception as e:
        print(f"🛑 ERREUR CRITIQUE : {e}")
        # FALLBACK : En cas d'échec total après réessais
        return {"user_id": user_id, "points": 0, "status": "fallback_error"}

# --- ROUTES ---

@app.get("/", tags=["Accueil"])
def read_root():
    return {"message": "Bienvenue sur l'API Sephora Résiliente !"}

@app.get("/loyalty/{user_id}", tags=["Résilience"])
async def check_loyalty(user_id: int):
    """
    Endpoint de démonstration : Récupère les points de fidélité
    en utilisant Timeout, Retry et Fallback.
    """
    data = await get_loyalty_with_timeout_and_fallback(user_id)
    return data

# --- RÉCUPÉRER TOUS LES PRODUITS ---
@app.get("/products", response_model=List[models.Product], tags=["Catalogue"])
def get_products(db: Session = Depends(get_db)):
    """Lit tous les produits depuis la table SQL."""

    # Génération du nombre aléatoire
    random_value = random.random()

    # Affichage pour debug / démonstration
    print(f"🎲 Valeur aléatoire générée = {random_value}")

    # Simulation d'un échec aléatoire
    if random_value < 0.7:  # 70% de chance d'échec
        print("❌ Simulation d'une panne API")
        raise HTTPException(
            status_code=500,
            detail="Erreur temporaire simulée"
        )

    print("✅ API OK")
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


# Nouveau endpoint

@app.get("/product-stock/{product_id}", tags=["Résilience"])
async def check_product_stock(product_id: int):
    """
    Démonstration Fallback :
    vérification du stock produit
    """
    data = await get_stock_with_timeout_and_fallback(product_id)
    return data