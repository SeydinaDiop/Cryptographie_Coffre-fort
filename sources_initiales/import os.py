import os
import getpass

# Fichier où les utilisateurs seront stockés
USER_DB_FILE = "users.txt"

# Fonction pour lire la base de données des utilisateurs sans utiliser json
def read_users():
    users = {}
    try:
        with open(USER_DB_FILE, "r") as f:
            for line in f:
                values = line.strip().split('|')
                if len(values) == 4:
                    username, salt, hashed_password, password_plain = values
                    users[username] = {"salt": salt, "hashed_password": hashed_password, "password_plain": password_plain}
                elif len(values) == 3:
                    username, salt, hashed_password = values
                    users[username] = {"salt": salt, "hashed_password": hashed_password, "password_plain": ""}
    except FileNotFoundError:
        pass
    return users

# Fonction pour sauvegarder la base de données des utilisateurs sans utiliser json
def write_users(users):
    with open(USER_DB_FILE, "w") as f:
        for username, data in users.items():
            f.write(f"{username}|{data['salt']}|{data['hashed_password']}|{data['password_plain']}\n")
    print("[DEBUG] Fichier 'users.txt' mis à jour avec succès.")

# Fonction pour créer un utilisateur
def create_user(username, password):
    # Générer un salt unique pour l'utilisateur (16 octets aléatoires)
    salt = os.urandom(16)

    # Hacher le mot de passe avec le salt en utilisant la fonction éponge
    hashed_password = sponge_hash(password + salt.hex())
    print(f"[DEBUG] Mot de passe haché pour l'utilisateur '{username}': {hashed_password}")

    # Charger la base de données des utilisateurs
    users = read_users()

    # Vérifier si l'utilisateur existe déjà
    if username in users:
        print("L'utilisateur existe déjà.")
        return

    # Ajouter l'utilisateur à la base de données
    users[username] = {
        "salt": salt.hex(),
        "hashed_password": hashed_password,
        "password_plain": password
    }

    # Sauvegarder la base de données
    write_users(users)

    print(f"Utilisateur '{username}' créé avec succès.")

# Fonction d'authentification d'un utilisateur
def authenticate_user(username, password):
    # Charger la base de données des utilisateurs
    users = read_users()

    # Vérifier si l'utilisateur existe
    if username not in users:
        print("Nom d'utilisateur incorrect.")
        return False

    # Récupérer les informations de l'utilisateur
    salt = users[username]["salt"]
    stored_hashed_password = users[username]["hashed_password"]

    # Hacher le mot de passe entré avec le salt stocké en utilisant la fonction éponge
    hashed_password = sponge_hash(password + salt)
    print(f"[DEBUG] Mot de passe haché pour l'authentification de l'utilisateur '{username}': {hashed_password}")

    # Comparer les hachages
    if hashed_password == stored_hashed_password:
        print("Authentification réussie.")
        return True
    else:
        print("Mot de passe incorrect.")
        return False

# Fonction éponge complète pour hachage basée sur les utilisateurs existants
def sponge_hash(data, rate=32, capacity=64, rounds=10):
    """
    Implémentation complète de la fonction éponge.
    - Absorption : les données sont absorbées par l'état.
    - Essorage : génère une sortie en essorant l'état.
    - Permutation : mélange les bits de l'état.
    """
    state = bytearray(rate + capacity)  # Initialiser l'état interne de taille rate + capacity

    # Phase d'absorption
    for i in range(0, len(data), rate):
        block = data[i:i + rate].encode('utf-8')  # Diviser les données en blocs
        for j in range(len(block)):
            state[j] ^= block[j]  # Mélanger chaque bloc avec l'état interne via XOR
        state = permutation(state, rounds)  # Appliquer une permutation sur l'état

    # Phase d'essorage
    output = bytearray()
    while len(output) < rate:  # Générer une sortie de longueur `rate`
        output.extend(state[:rate])  # Extraire la partie "rate" de l'état
        state = permutation(state, rounds)  # Mélanger à nouveau l'état

    return output[:rate].hex()  # Retourner la sortie sous forme hexadécimale

# Fonction de permutation avec plusieurs itérations
def permutation(state, rounds):
    """
    Fonction de permutation pour mélanger l'état.
    - Mélange sur plusieurs itérations.
    """
    constants = [0xA3, 0x5F, 0xC7, 0x1D, 0x9B, 0x4E, 0x7A, 0xD1]  # Constantes pour renforcer la permutation
    for _ in range(rounds):
        for i in range(len(state)):
            # Rotation circulaire des bits à gauche
            state[i] = ((state[i] << 3) & 0xFF) | ((state[i] >> 5) & 0x07)
            # XOR avec une constante
            state[i] ^= constants[i % len(constants)]
    return state

# Demander à l'utilisateur de créer un compte ou de se connecter
def main():
    while True:
        action = input("Voulez-vous (1) créer un utilisateur ou (2) vous authentifier ? (1/2/q pour quitter) : ")
        if action == '1':
            username = input("Entrez le nom d'utilisateur : ")
            password = getpass.getpass("Entrez le mot de passe : ")  # Utiliser getpass pour masquer le mot de passe
            create_user(username, password)
        elif action == '2':
            username = input("Entrez le nom d'utilisateur : ")
            if username not in read_users():
                print("Nom d'utilisateur incorrect.")
                continue
            password = getpass.getpass("Entrez le mot de passe : ")  # Utiliser getpass pour masquer le mot de passe
            authenticate_user(username, password)
        elif action.lower() == 'q':
            print("Au revoir!")
            break
        else:
            print("Choix invalide. Veuillez réessayer.")

# Lancer le programme principal
if __name__ == "__main__":
    main()
