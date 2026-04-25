import requests

# Endpoint de démonstration Fallback
URL = "http://127.0.0.1:8000/product-stock/1"

print("--- TEST DU FALLBACK (Stock Produit) ---")

try:
    response = requests.get(URL)
    data = response.json()

    # Vérification si fallback utilisé
    if "fallback" in data.get("status", ""):
        print("ℹ️ Le service de stock est indisponible.")
        print("📦 Affichage du plan B : stock inconnu")
        print(f"Stock affiché : {data['stock']} unité(s)")
    else:
        print("✅ Vérification du stock réussie")
        print(f"📦 Stock disponible : {data['stock']} unité(s)")

except Exception:
    # Fallback ultime côté client
    print("❌ API injoignable")
    print("📦 Mode hors ligne : stock indisponible")