import random
import os

# Fonction pour vérifier si un nombre est premier
def is_prime(n):
    if n != int(n):
        return False
    n = int(n)
    if n in (0, 1, 4, 6, 8, 9):
        return False
    if n in (2, 3, 5, 7):
        return True

    s = 0
    d = n - 1
    while d % 2 == 0:
        d //= 2
        s += 1
    assert (2**s * d == n - 1)

    def trial_composite(a):
        if pow(a, d, n) == 1:
            return False
        for i in range(s):
            if pow(a, 2**i * d, n) == n - 1:
                return False
        return True

    for _ in range(8):
        a = random.randrange(2, n)
        if trial_composite(a):
            return False
    return True

# Génération de clés RSA
def generate_key_pair(key_size=16):  # Note: key_size=16 pour simplifier les tests
    def generate_large_prime():
        while True:
            num = random.getrandbits(key_size)
            if is_prime(num):
                return num

    p = generate_large_prime()
    q = generate_large_prime()
    n = p * q
    phi = (p - 1) * (q - 1)

    e = random.randrange(2, phi)
    while gcd(e, phi) != 1:
        e = random.randrange(2, phi)

    d = modular_inverse(e, phi)
    return (e, n), (d, n)

# Fonction PGCD
def gcd(a, b):
    while b:
        a, b = b, a % b
    return a

# Inverse modulaire
def modular_inverse(a, m):
    m0, x0, x1 = m, 0, 1
    while a > 1:
        q = a // m
        m, a = a % m, m
        x0, x1 = x1 - q * x0, x0
    return x1 + m0 if x1 < 0 else x1

# Fonction de chiffrement RSA
def encrypt_rsa(file_path, public_key):
    e, n = public_key
    try:
        with open(file_path, 'rb') as file:
            plaintext = file.read()
        encrypted_data = [pow(byte, e, n) for byte in plaintext]
        output_path = file_path + ".enc"
        with open(output_path, 'w') as encrypted_file:
            encrypted_file.write(",".join(map(str, encrypted_data)))
        print(f"Fichier chiffré enregistré : {output_path}")
    except Exception as ex:
        print(f"Erreur lors du chiffrement du fichier {file_path}: {ex}")

# Fonction de déchiffrement RSA
def decrypt_rsa(encrypted_path, private_key):
    d, n = private_key
    try:
        with open(encrypted_path, 'r') as encrypted_file:
            encrypted_data = list(map(int, encrypted_file.read().split(",")))
        decrypted_data = bytes([pow(char, d, n) for char in encrypted_data])
        output_path = encrypted_path.replace(".enc", ".dec")
        with open(output_path, 'wb') as decrypted_file:
            decrypted_file.write(decrypted_data)
        print(f"Fichier déchiffré enregistré : {output_path}")
    except Exception as ex:
        print(f"Erreur lors du déchiffrement du fichier {encrypted_path}: {ex}")

# Fonction principale
def main():
    # Génération des clés
    public_key, private_key = generate_key_pair(16)  # Taille réduite pour simplifier
    print(f"Clé publique : {public_key}")
    print(f"Clé privée : {private_key}")

    # Sélection des fichiers
    directory = input("Entrez le chemin du répertoire ou du fichier à traiter : ").strip()
    if os.path.isfile(directory):  # Un seul fichier
        # Chiffrer le fichier
        encrypt_rsa(directory, public_key)

        # Déchiffrer le fichier
        encrypted_path = directory + ".enc"
        decrypt_rsa(encrypted_path, private_key)

    elif os.path.isdir(directory):  # Plusieurs fichiers dans un dossier
        files = [os.path.join(directory, f) for f in os.listdir(directory) if os.path.isfile(os.path.join(directory, f))]
        for file in files:
            print(f"Traitement du fichier : {file}")
            encrypt_rsa(file, public_key)
            decrypt_rsa(file + ".enc", private_key)
    else:
        print("Le chemin spécifié n'est ni un fichier ni un répertoire valide.")

# Exécution du script
if __name__ == "__main__":
    main()
