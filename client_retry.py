import requests
import time

URL = "http://127.0.0.1:8000/products"
MAX_TENTATIVES = 5 # Exemple avec 3

print("--- TEST DU RETRY ---")

for tentative in range(1, MAX_TENTATIVES + 1):
    try:
        print(f"Tentative {tentative}...")

        # appel API
        response = requests.get(URL, timeout=2)

        # transforme HTTP 500 en exception
        response.raise_for_status()

        print("✅ Connexion réussie au catalogue !")
        print("Réponse :", response.json())

        break

    except requests.exceptions.RequestException as e:
        print(f"⚠️ Erreur détectée : {e}")

        if tentative < MAX_TENTATIVES:
            print("⏳ On attend 2 secondes avant de réessayer...")
            time.sleep(2)
        else:
            print("❌ Échec définitif après 3 essais.")