from sqlalchemy import Column, Integer, String, Float, Boolean
from pydantic import BaseModel
from database import Base

# --- MODÈLE SQLALCHEMY (Table de la base de données) ---
class ProductDB(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    brand = Column(String)
    price = Column(Float)
    category = Column(String)
    in_stock = Column(Boolean, default=True)

# --- SCHÉMAS PYDANTIC (Validation des données API) ---
class ProductBase(BaseModel):
    name: str
    brand: str
    price: float
    category: str
    in_stock: bool = True

class ProductCreate(ProductBase):
    pass # Utilisé pour la création (POST)

class Product(ProductBase):
    id: int # Utilisé pour la réponse (contient l'ID généré)

    class Config:
        from_attributes = True # Permet de convertir un modèle SQL en Pydantic
