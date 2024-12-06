import os

# Implémentation d'une fonction éponge améliorée pour la dérivation de clé avec une meilleure sécurité

def custom_kdf_sponge(password, salt=None, rate=32, capacity=64, iterations=1000, key_length=256):
    """
    Implémentation d'une fonction de dérivation de clé (KDF) basée sur une fonction éponge améliorée.
    
    Arguments :
    - password : le mot de passe de l'utilisateur
    - salt : une valeur aléatoire pour renforcer la sécurité (générée si non fournie)
    - rate : taille en octets de la partie de l'état absorbée à chaque tour (par défaut 32)
    - capacity : taille en octets de la partie de l'état qui reste protégée (par défaut 64)
    - iterations : nombre d'itérations pour le processus de hachage
    - key_length : taille en bits de la clé finale
    
    Retourne :
    - derived_key : la clé dérivée de longueur `key_length`
    """
    if salt is None:
        salt = os.urandom(16)  # Générer un salt aléatoire si aucun n'est fourni
    
    # Convertir le mot de passe et le salt en bytes, puis les combiner
    input_data = (password + salt.hex()).encode('utf-8')
    
    # Initialiser l'état de la fonction éponge avec une taille (rate + capacity)
    state_size = rate + capacity
    state = bytearray(state_size)
    
    # Phase d'absorption : absorber les données dans l'état
    for i in range(0, len(input_data), rate):
        block = input_data[i:i + rate]
        for j in range(len(block)):
            state[j] ^= block[j]  # XOR du bloc avec la partie "rate" de l'état
        state = improved_permutation(state)  # Appliquer une fonction de permutation améliorée pour mélanger l'état
    
    # Phase d'essorage : générer la sortie souhaitée
    output = bytearray()
    while len(output) < key_length // 8:
        output.extend(state[:rate])  # Ajouter la partie "rate" de l'état à la sortie
        state = improved_permutation(state)  # Appliquer la permutation pour continuer l'essorage
    
    # Retourner la clé dérivée de la longueur souhaitée
    return output[:key_length // 8].hex()

def improved_permutation(state):
    """
    Fonction de permutation améliorée pour mélanger l'état de manière plus sécurisée.
    Cette fonction applique des rotations de bits, des XOR avec des constantes et des substitutions.
    
    Arguments :
    - state : l'état interne à mélanger (sous forme de bytearray)
    
    Retourne :
    - state : l'état mélangé
    """
    # Constantes pour le mélange
    constants = [0xA3, 0x5F, 0xC7, 0x1D, 0x9B, 0x4E, 0x7A, 0xD1]
    
    for i in range(len(state)):
        # Rotation des bits à gauche
        state[i] = ((state[i] << 3) & 0xFF) | ((state[i] >> 5) & 0x07)
        # XOR avec une constante (choisie en fonction de l'indice)
        state[i] ^= constants[i % len(constants)]
        # Substitution basée sur une simple table de valeurs
        state[i] = (state[i] * 17) % 256  # Multiplier par une valeur première et réduire modulo 256
    
    # Effectuer plusieurs tours de permutation pour un meilleur mélange
    for _ in range(4):
        for i in range(1, len(state)):
            state[i] ^= state[i - 1]  # Diffuser l'effet à travers l'état entier
    
    return state

# Exemple d'utilisation de la fonction KDF basée sur une fonction éponge améliorée
password = "Anta"
salt = None  # Un salt sera généré automatiquement

derived_key = custom_kdf_sponge(password, salt)
print("Clé dérivée :", derived_key)
