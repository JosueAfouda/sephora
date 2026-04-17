from pydantic import BaseModel
from typing import Optional

# Modèle pour la création d'un produit (données envoyées par l'utilisateur)
class ProductCreate(BaseModel):
    name: str
    brand: str
    price: float
    category: str
    in_stock: bool = True

# Modèle complet (données renvoyées par l'API avec l'identifiant unique)
class Product(ProductCreate):
    id: int
