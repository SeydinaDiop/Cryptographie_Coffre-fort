import random
import math

def is_prime(n, k=10):  # Test de primalité avec Rabin-Miller
    """Teste si un nombre est probablement premier avec le test de Rabin-Miller."""
    if n <= 1:
        return False
    if n <= 3:
        return True
    if n % 2 == 0:
        return False

    # Écriture de n - 1 sous la forme d * 2^r
    r, d = 0, n - 1
    while d % 2 == 0:
        r += 1
        d //= 2

    # Effectuer le test de Rabin-Miller k fois pour plus de sécurité
    for _ in range(k):
        a = random.randint(2, n - 2)
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True

def generate_large_prime(bits=512):
    """Génère un nombre premier de la taille spécifiée en bits."""
    while True:
        prime_candidate = random.getrandbits(bits) | 1  # Assurer que le nombre est impair
        if is_prime(prime_candidate):
            return prime_candidate

def generate_rsa_keys(bits=1024):
    """Génère un couple de clés RSA (publique et privée) avec des clés de bits spécifiés."""
    # Génère deux grands nombres premiers p et q
    p = generate_large_prime(bits // 2)
    q = generate_large_prime(bits // 2)
    
    # Assurer que p != q
    while p == q:
        q = generate_large_prime(bits // 2)
    
    # Calcul de n et φ(n)
    n = p * q
    phi_n = (p - 1) * (q - 1)
    
    # Choisir e tel que 1 < e < φ(n) et gcd(e, φ(n)) = 1
    e = 65537  # Exposant public standard
    while math.gcd(e, phi_n) != 1:
        p = generate_large_prime(bits // 2)
        q = generate_large_prime(bits // 2)
        phi_n = (p - 1) * (q - 1)

    # Calcul de d, l'inverse modulaire de e mod φ(n)
    d = pow(e, -1, phi_n)
    
    # Clé publique et privée
    public_key = (e, n)
    private_key = (d, n)
    
    return public_key, private_key

# Exemple d'utilisation
public_key, private_key = generate_rsa_keys()
print("Clé publique:", public_key)
print("Clé privée:", private_key)
