import asyncio
import random
import functools
from typing import Callable, Any

# --- MÉCANISME DE RETRY (RÉESSAI) ---
def retry_async(max_retries: int = 3, delay: float = 1.0):
    """
    Décorateur pour réessayer une fonction asynchrone en cas d'échec.
    """
    def decorator(func: Callable):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(1, max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    print(f"⚠️ Tentative {attempt}/{max_retries} échouée pour {func.__name__}: {e}")
                    last_exception = e
                    if attempt < max_retries:
                        await asyncio.sleep(delay * attempt) # Backoff simple
            raise last_exception
        return wrapper
    return decorator

# --- SIMULATION D'UNE DÉPENDANCE EXTERNE ---
async def call_external_loyalty_service(user_id: int):
    """
    Simule un appel à une API externe de fidélité.
    Cette API est volontairement instable :
    - 40% de chances de succès immédiat
    - 30% de chances d'être très lente (Timeout)
    - 30% de chances d'échouer lamentablement (Erreur)
    """
    chance = random.random()
    
    if chance < 0.3: # Simulation lenteur
        await asyncio.sleep(5)
        return {"user_id": user_id, "points": 150, "status": "slow_success"}
    
    if chance < 0.6: # Simulation erreur
        raise Exception("Service de fidélité indisponible (Erreur 503)")
    
    return {"user_id": user_id, "points": 150, "status": "fast_success"}
