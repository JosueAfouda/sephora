import requests
import time

URL = "http://127.0.0.1:8000/products"
MAX_TENTATIVES = 3

print("--- TEST DU RETRY ---")

for tentative in range(1, MAX_TENTATIVES + 1):
    try:
        print(f"Tentative {tentative}...")
        response = requests.get(URL)
        
        # Si la requête réussit (Code 200)
        if response.status_code == 200:
            print("✅ Connexion réussie au catalogue !")
            break # On sort de la boucle
            
    except requests.exceptions.ConnectionError:
        print("⚠️ Problème de connexion...")
        if tentative < MAX_TENTATIVES:
            print("On attend 2 secondes avant de réessayer...")
            time.sleep(2)
        else:
            print("❌ Échec définitif après 3 essais.")
