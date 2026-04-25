import requests

# URL de notre API Sephora
URL = "http://127.0.0.1:8000/products/1"

print("--- TEST DU TIMEOUT ---")

try:
    # On fixe un timeout très court (0.5 seconde) pour forcer le test
    # Si le serveur met plus de 0.5s, une exception est levée
    response = requests.get(URL, timeout=0.5) # changer après à 0.001
    print(f"Succès ! Produit trouvé : {response.json()['name']}")

except requests.exceptions.Timeout:
    print("❌ Erreur : Le serveur est trop lent. On arrête d'attendre.")
except Exception as e:
    print(f"❌ Autre erreur : {e}")
