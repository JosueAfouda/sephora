# 📚 Guide de Résilience API : Retry, Fallback & Timeout

Ce document présente les concepts fondamentaux pour rendre une API "incassable" face aux pannes réseau et aux services instables.

---

## 1. Introduction

Dans un monde connecté, une API ne travaille jamais seule. Elle dépend de bases de données, de services de paiement ou d'API tierces. Mais que se passe-t-il quand l'un de ces services tombe en panne ?
Sans **résilience**, votre API plante et l'utilisateur reçoit une erreur. Avec la résilience, votre application s'adapte, réessaie et propose des solutions de secours.

---

## 2. Théorie : Le Triptyque de la Résilience

### A. Le Timeout (Délai d'attente)
C'est la règle du : *"Je n'attendrai pas éternellement"*. 
*   **Problème :** Si un service externe est lent, il bloque votre application et consomme vos ressources.
*   **Solution :** On définit une limite (ex: 2 secondes). Si le service ne répond pas, on coupe la connexion.

### B. Le Retry (Réessai)
C'est la règle du : *"C'était peut-être juste un bug passager"*.
*   **Problème :** Parfois, une erreur est due à une micro-coupure réseau.
*   **Solution :** On tente l'appel 2 ou 3 fois avant d'abandonner, souvent avec un délai croissant (Backoff).

### C. Le Fallback (Solution de repli)
C'est la règle du : *"Plan B"*.
*   **Problème :** Le service est définitivement hors-ligne.
*   **Solution :** Au lieu de renvoyer une erreur `500`, on renvoie une réponse dégradée mais utile (ex: des données en cache ou une valeur par défaut comme "0 points").

---

## 3. Cas d'utilisation réels

*   **E-commerce (Sephora) :** L'affichage d'un produit ne doit pas bloquer si le service de calcul des points de fidélité est lent. On affiche le produit et "0 points" (Fallback).
*   **Paiement :** Si la passerelle de paiement échoue une fois sur un problème réseau, on réessaie automatiquement (Retry).
*   **Logistique :** Si le calcul des frais de port prend trop de temps, on applique un tarif forfaitaire par défaut (Timeout + Fallback).

---

## 4. Implémentation technique dans FastAPI

Nous avons ajouté une couche de résilience entre `main.py` (nos routes) et les services externes.
1.  **Décorateurs :** Pour réutiliser la logique de Retry sur n'importe quelle fonction.
2.  **Asyncio :** Pour gérer les Timeouts de manière asynchrone sans bloquer le serveur.
3.  **Blocs Try/Except :** Pour capturer les échecs et déclencher le Fallback.

---

## 5. Code complet (Implémentation Sephora)

### 📂 resilience.py (La logique réutilisable)
```python
import asyncio
import random
import functools

# MÉCANISME DE RETRY
def retry_async(max_retries: int = 3, delay: float = 1.0):
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            for attempt in range(1, max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    print(f"Tentative {attempt} échouée...")
                    if attempt == max_retries: raise e
                    await asyncio.sleep(delay)
            return await func(*args, **kwargs)
        return wrapper
    return decorator

# SIMULATION D'UN SERVICE EXTERNE INSTABLE
async def call_external_loyalty_service(user_id: int):
    chance = random.random()
    if chance < 0.3: await asyncio.sleep(5) # Simulation lenteur
    if chance < 0.6: raise Exception("Erreur 503") # Simulation panne
    return {"points": 150}
```

### 📂 main.py (Intégration FastAPI)
```python
@app.get("/loyalty/{user_id}")
async def check_loyalty(user_id: int):
    try:
        # On combine RETRY et TIMEOUT
        data = await asyncio.wait_for(
            get_loyalty_with_retry(user_id), 
            timeout=2.0
        )
        return data
    except (asyncio.TimeoutError, Exception):
        # FALLBACK : Valeur par défaut
        return {"user_id": user_id, "points": 0, "status": "fallback"}
```

---

## 6. Scénarios de test et démonstration

Pour tester, lancez le serveur : `uvicorn main:app --reload` et allez sur `/loyalty/1`.

### Scénario A : Le succès rapide (40% de chance)
*   **Observation :** Réponse immédiate.
*   **Résultat :** `{"points": 150, "status": "fast_success"}`

### Scénario B : La panne passagère (Retry en action)
*   **Observation :** Dans les logs du terminal, vous verrez "⚠️ Tentative 1/3 échouée".
*   **Résultat :** L'API finit par répondre succès après un réessai.

### Scénario C : Le service trop lent (Timeout + Fallback)
*   **Observation :** Le service met plus de 2 secondes.
*   **Résultat :** `{"points": 0, "status": "fallback_timeout"}` (L'utilisateur n'attend pas indéfiniment).

---

## 7. Simulation Client (Exemples concrets)

### A. Le Timeout : "Le Client Impatient"
```python
import requests
URL = "http://127.0.0.1:8000/products/1"
try:
    response = requests.get(URL, timeout=0.5)
    print(f"Succès ! Produit : {response.json()['name']}")
except requests.exceptions.Timeout:
    print("❌ Erreur : Le serveur est trop lent.")
```

### B. Le Retry : "Le Client Persévérant"
```python
import requests
import time
URL = "http://127.0.0.1:8000/products"
for tentative in range(1, 4):
    try:
        print(f"Tentative {tentative}...")
        response = requests.get(URL)
        if response.status_code == 200:
            print("✅ Connexion réussie !")
            break
    except requests.exceptions.ConnectionError:
        print("⚠️ Problème de connexion...")
        time.sleep(2)
```

### C. Le Fallback : "Le Plan B"
```python
import requests
URL = "http://127.0.0.1:8000/loyalty/1"
try:
    response = requests.get(URL)
    data = response.json()
    if "fallback" in data.get("status", ""):
        print(f"ℹ️ Service indisponible. Points (Plan B) : {data['points']} pts")
    else:
        print(f"✅ Vos points : {data['points']} pts")
except Exception:
    print("❌ API injoignable. Mode hors-ligne.")
```

---

## 8. Guide de Démonstration (Paramètres à varier)

### A. Démonstration du Timeout
Modifier `requests.get(..., timeout=X)` (Client) ou `asyncio.wait_for(..., timeout=X)` (Serveur).
*   **Client pressé vs Serveur Patient :** Montrez que si le client coupe avant le serveur, il ne reçoit pas le Fallback.

### B. Démonstration du Retry
Modifier `@resilience.retry_async(max_retries=X, delay=Y)` dans `main.py`.
*   **Max Retries (Tentatives) :** Passez à `max_retries=10`. Si le service simule une panne, montrez dans les logs que le serveur s'acharne jusqu'à réussir.
*   **Delay (Patience) :** Augmentez le délai à `delay=5.0`. Montrez que l'API devient très lente car elle attend longtemps entre chaque essai.
*   **Simulation de Panne :** Dans `resilience.py`, changez `if chance < 0.6` par `if True`. Le service échouera TOUJOURS. Montrez que même après tous les réessais, le système finit par basculer sur le Fallback.

### C. Démonstration du Fallback
Modifier le bloc `except` dans `main.py`.
*   **Changement de stratégie :** Au lieu de renvoyer `0 points`, renvoyez une liste de messages promotionnels ou des données "statiques" (ex: "Connectez-vous plus tard pour voir vos points").
*   **Expérience Utilisateur :** Comparez l'affichage d'une page d'erreur `500` (sans fallback) avec une page qui fonctionne mais affiche "Service de fidélité en maintenance" (avec fallback). Montrez que le code HTTP reste `200 OK`.

---

## 9. Conclusion pédagogique

La résilience ne consiste pas à éviter les erreurs, mais à les **gérer avec élégance**. 
*   Le **Timeout** protège vos ressources.
*   Le **Retry** corrige les erreurs éphémères.
*   Le **Fallback** sauve l'expérience utilisateur.

**Vers la production :** Pour des systèmes encore plus gros, on utiliserait un **Circuit Breaker** (Disjoncteur), qui arrête d'appeler un service s'il détecte qu'il est "mort" depuis longtemps, évitant ainsi de gaspiller de l'énergie inutilement.
