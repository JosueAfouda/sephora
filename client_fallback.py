import requests

# On appelle l'endpoint résilient que nous avons créé
URL = "http://127.0.0.1:8000/loyalty/1"

print("--- TEST DU FALLBACK ---")

try:
    response = requests.get(URL)
    data = response.json()
    
    # On regarde le statut renvoyé par l'API
    if "fallback" in data.get("status", ""):
        print("ℹ️ Note : Le service de fidélité est indisponible.")
        print(f"Points (Plan B) : {data['points']} pts")
    else:
        print(f"✅ Vos points de fidélité : {data['points']} pts")

except Exception as e:
    # Fallback ultime au niveau du client si même l'API ne répond pas
    print("❌ L'API est injoignable. Affichage du mode hors-ligne.")
    print("Points : Données indisponibles")
