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


Pour démontrer le Timeout, remplacer 0.5 par 0.001 au niveau du Client (fichier client_timeout.py). ça veut dire que le Client ne veut pas attendre plus de 0.001s pour avoir la réponse fournie par l'API. Donc étant donné pour la requète de récupération du produit 1 ("http://127.0.0.1:8000/products/1"), ça a fait plus de 0.001s (en tout cas dans ma machine qui joue le rôle de serveur), alors une exception est levée et le message "❌ Erreur : Le serveur est trop lent. On arrête d'attendre." va s'afficher.

Le Timeout (délai d'attente) qui est spécifié au niveau de l'API en elle-même n'est pas fait au hasard. Cela est déterminé par les Tests  lors du développement de l'API. Et dans la vie réelle, cela peut être aussi dû à un pricing d'un Service payant. 

Exemple :

Supposons que l'Application (API) propose un service payant de traitement de vidéos YouTube.

Cela veut dire que l'API est déployée dans un serveur qui a la capacité de traiter les vidéos des utilisateurs et de manière rapide. Cela a un côut qui est souvent facturé dans le Cloud (machine virtuelles au niveau de AWS, Microsoft Azure ou Google Cloud Platform). Donc il faut que ce service soit rentable donc permettre de payer la location du serveur et dégager un bénéfice.
Par exemple, le développeur peut mettre en place ce pricing : 500MB à 5€, 1GB à 7€ et 10GB à 60€. Cela voudrait dire que lors du développement des tests ont été faits sur des vidéos de différentes tailles afin de déterminer leur durée respective de traitement. Et cette durée de traitement est directement liée au Timeout qui sera défini dynamiquement pour chaque utilisateur selon l'abonnement auquel il a souscrit.
Supposons que pour traiter une vidéo de 1GB, l'app prend 3 secondes. Cela veut dire que le Timeout pour ce type de vidéo (1GB) peut-ètre défini à 4s. Donc si l'utilisateur qui a payé un abonnement lui permettant d'uploader uuniquement une vidéo d'au plus 1GB, tente d'uploader une vidéo de 10GB le timeout sera dépassé et une message d'erreur lui sera fourni disant par exemple : "Votre fichier dépasse la taille autorisée par votre abonnement. pour continuer, veuillez souscrire à un abonnement de 10GB minimum."


**Exemple d'exxplication pédagigique relative à une boutique en ligne**

Dans une boutique en ligne, il ne faut jamais bloquer un achat à cause d’un service externe lent.

Par exemple, si la vérification des points de fidélité prend trop de temps, le client risque d’abandonner son panier.

Le Timeout permet de fixer une limite d’attente, par exemple 2 secondes.

Si le service ne répond pas à temps, l’API arrête l’attente et applique une solution de secours appelée Fallback.

Ainsi, le paiement continue normalement, ce qui améliore l’expérience utilisateur et protège le chiffre d’affaires.


Client (Mobile) ----> l'App (Temu) [l'API (panier)   --->  API (Fidelisation CLient)]



### B. Démonstration du Retry


**Partie du Code à mettre dans main.py** partie récupérer tous les produits :

```python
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
```

**Au niveau du Client pour démontrer le retry (script client_retry.py), mettre ce code :***

```python
import requests
import time

URL = "http://127.0.0.1:8000/products"
MAX_TENTATIVES = 5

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
```

Veuillex d'abord lancer l'API dans un terminal : uvicorn main:app --reload


Dans un autre terminal, exécutez : python client_retry.py

Cela va simuler les tentatives au niveau du Client.

Allez regarder le terminal de l'API et voir les nonmbres aléatoires qui sont générés.

**Explication** :

La panne qui est simulée au niveau de l'API (fichier main.py, partie récupérer tous les produits) est relative à un processus aléatoire. En fait si le nomnbre aléatoire généré est < 0.7 alors l'API est en panne et sinon l'API fonctionne bien donc le client a sa réponse. 

Au cas où il y a une panne (nombre aléatoire < 0.7), le Client passe à une autre tentative.



### C. Démonstration du Fallback

Le Fallback est un composant de la résilience d'un système qui permet de passer à un plan B.

Exemple : 

python client_fallback.py

Ici, j’ai simulé un service externe de gestion de stock produit volontairement trop lent.

Mon API attend au maximum 2 secondes grâce au Timeout.

Comme le service met plus de temps à répondre, le Timeout se déclenche.

Au lieu de renvoyer une erreur au client, l’API applique un mécanisme de Fallback.

Elle renvoie alors une valeur par défaut : stock = 0.

Message envoyé au Client : 

📦 Affichage du plan B : stock inconnu
Stock affiché : 0 unité(s)

Cela permet de ne pas bloquer la consultation du produit et d’assurer une bonne expérience utilisateur.


---

## 9. Conclusion pédagogique

La résilience ne consiste pas à éviter les erreurs, mais à les **gérer avec élégance**. 
*   Le **Timeout** protège vos ressources.
*   Le **Retry** corrige les erreurs éphémères.
*   Le **Fallback** sauve l'expérience utilisateur en proposant un plan B.






Fichier audio -------> Application (IA) -------> Compte rendu prêt à envoyer par mail

Fichier audio -------> TRanscription (petite text defaut)------> Resumé (200 mots) ------> Traduction -------> Compte rendu prêt à envoyer par mail


CV (par defaut CV managment) en PDF ----------> Les offres d'emploi qui match avec ton CV

Tentative 1 :
random.random() : 0.1
0.1 < 0.7 donc erreur 

Tentative 2 :
random.random() : 0.5
0.1 < 0.7 donc erreur 


Tentative 2 :
random.random() : 1
1 > 0.7 donc succès


0.55555556325





n = f(1 +0.5*55)