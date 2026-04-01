from .legacy_crypto_stack import LegacyCryptoStack


LINE = "=" * 58


def ask(prompt):
    return input(prompt).strip()


def pause():
    input("\nAppuyer sur Entree pour revoir le menu...")


def print_header(current_user=None):
    print(f"\n{LINE}")
    print("  PKI + COFFRE NUMERIQUE")
    print("  Auteur : Seydina DIOP")
    if current_user:
        print(f"  Utilisateur connecte : {current_user}")
    print(LINE)


def print_menu():
    print("\n  1. Reinitialiser l'etat du projet")
    print("")
    print("[Utilisateurs et certificats]")
    print("  2. Creer un utilisateur")
    print("  3. Lister les utilisateurs")
    print("  4. Generer un certificat utilisateur")
    print("  5. Verifier un certificat utilisateur")
    print("  6. Authentifier un utilisateur")
    print("")
    print("[Coffre numerique]")
    print("  7. Stocker un texte dans le coffre")
    print("  8. Stocker un fichier dans le coffre")
    print("  9. Lire un document du coffre")
    print(" 10. Lister les documents du coffre")
    print(" 11. Simuler une alteration")
    print("")
    print("  0. Quitter")
    print("-" * 58)


def user_exists(stack, username):
    return username in stack.list_users()


def require_authenticated(current_user):
    if not current_user:
        print("[INFO] Acces refuse. Authentifiez-vous d'abord.")
        return False
    return True


def create_user(stack):
    username = ask("Nom utilisateur: ")
    password = ask("Mot de passe: ")
    stack.register_user(username, password)
    print(f"[OK] Utilisateur {username} cree.")


def generate_certificate(stack):
    username = ask("Nom utilisateur: ")
    if not user_exists(stack, username):
        print("[INFO] Utilisateur inexistant. Cree d'abord le compte.")
        return
    password = ask("Mot de passe: ")
    stack.issue_certificate(username, password)
    print(f"[OK] Certificat genere pour {username}.")


def verify_certificate(stack):
    username = ask("Nom utilisateur: ")
    if not user_exists(stack, username):
        print("[INFO] Utilisateur inexistant. Cree d'abord le compte.")
        return
    is_valid = stack.verify_certificate(username)
    print("[OK] Certificat valide" if is_valid else "[ERREUR] Certificat invalide")


def authenticate_user(stack):
    username = ask("Nom utilisateur: ")
    password = ask("Mot de passe: ")
    is_valid = stack.authenticate(username, password)
    print("[OK] Authentification reussie" if is_valid else "[ERREUR] Authentification echouee")
    return (username, password) if is_valid else (None, None)


def store_text(stack, current_user, current_password):
    document_name = ask("Nom du document: ")
    text = ask("Texte a stocker: ")
    result = stack.store_text_document(current_user, current_password, document_name, text)
    print(f"[OK] Document chiffre : {result['cipher_path']}")
    print(f"[OK] Metadonnees RSA : {result['meta_path']}")


def store_file(stack, current_user, current_password):
    document_name = ask("Nom du document: ")
    source_path = ask("Chemin du fichier: ")
    result = stack.store_file_document(current_user, current_password, document_name, source_path)
    print(f"[OK] Document chiffre : {result['cipher_path']}")
    print(f"[OK] Metadonnees RSA : {result['meta_path']}")


def read_document(stack, current_user, current_password):
    document_name = ask("Nom du document: ")
    content = stack.read_document(current_user, current_password, document_name)
    print("[CONTENU DECHIFFRE]")
    try:
        print(content.decode("utf-8"))
    except UnicodeDecodeError:
        print(content.hex())


def list_users(stack):
    users = stack.list_users()
    if not users:
        print("[INFO] Aucun utilisateur")
        return
    print("[UTILISATEURS]")
    for user in users:
        print(f" - {user}")


def list_documents(stack):
    documents = stack.list_documents()
    if not documents:
        print("[INFO] Aucun document")
        return
    print("[DOCUMENTS]")
    for document in documents:
        print(f" - {document}")


def tamper_document(stack):
    document_name = ask("Nom du document: ")
    stack.tamper_document(document_name)
    print("[OK] Alteration du document effectuee.")


def main():
    stack = LegacyCryptoStack()
    current_user = None
    current_password = None
    while True:
        print_header(current_user)
        print_menu()
        choice = ask("\nChoix: ")
        try:
            if choice == "1":
                stack.reset_state()
                current_user = None
                current_password = None
                print("[OK] Etat reinitialise.")
            elif choice == "2":
                create_user(stack)
            elif choice == "3":
                list_users(stack)
            elif choice == "4":
                generate_certificate(stack)
            elif choice == "5":
                verify_certificate(stack)
            elif choice == "6":
                current_user, current_password = authenticate_user(stack)
            elif choice == "7":
                if require_authenticated(current_user):
                    store_text(stack, current_user, current_password)
            elif choice == "8":
                if require_authenticated(current_user):
                    store_file(stack, current_user, current_password)
            elif choice == "9":
                if require_authenticated(current_user):
                    read_document(stack, current_user, current_password)
            elif choice == "10":
                if require_authenticated(current_user):
                    list_documents(stack)
            elif choice == "11":
                if require_authenticated(current_user):
                    tamper_document(stack)
            elif choice == "0":
                print("[FIN] Fermeture de l'application.")
                break
            else:
                print("[ERREUR] Choix invalide.")
        except Exception as exc:
            print(f"[ERREUR] {exc}")
        if choice != "0":
            pause()


if __name__ == "__main__":
    main()
