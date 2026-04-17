from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# URL de la base de données SQLite (le fichier s'appellera sephora.db)
SQLALCHEMY_DATABASE_URL = "sqlite:///./sephora.db"

# Création du moteur de base de données
# check_same_thread=False est nécessaire uniquement pour SQLite
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Création d'une session (le lien entre Python et la base)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Classe de base pour nos modèles SQLAlchemy
Base = declarative_base()

# Fonction utilitaire pour obtenir la session de base de données
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
