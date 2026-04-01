import json
import os
import shutil
import tempfile
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader

LEGACY_SOURCES_DIR = "sources_initiales"


def load_python_file(module_name, path):
    loader = SourceFileLoader(module_name, path)
    spec = spec_from_loader(module_name, loader)
    module = module_from_spec(spec)
    loader.exec_module(module)
    return module


class LegacyCryptoStack:
    def __init__(self, base_dir="legacy_demo_state"):
        self.base_dir = os.path.abspath(base_dir)
        self.secure_user_db = os.path.join(self.base_dir, "users_secure.txt")
        self.legacy_user_db = os.path.join(self.base_dir, "users_legacy.txt")
        self.cert_dir = os.path.join(self.base_dir, "certificates")
        self.ca_dir = os.path.join(self.base_dir, "ca")
        self.server_cert_dir = os.path.join(self.base_dir, "server_certificates")
        self.rsa_dir = os.path.join(self.base_dir, "rsa_keys")
        self.vault_dir = os.path.join(self.base_dir, "vault")
        self.meta_dir = os.path.join(self.base_dir, "vault_meta")
        self.temp_dir = os.path.join(self.base_dir, "tmp")
        self._load_modules()
        self._configure_modules()
        self.ensure_state()

    def _load_modules(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        legacy_root = os.path.join(root, LEGACY_SOURCES_DIR)
        self.user_mod = load_python_file("legacy_user_mod", os.path.join(legacy_root, "import os.py"))
        self.rsa_mod = load_python_file("legacy_rsa_mod", os.path.join(legacy_root, "chiffrer_dechiffrer_rsa.py"))
        self.cert_mod = load_python_file(
            "legacy_cert_mod",
            os.path.join(legacy_root, "double sens avec mot de passe"),
        )
        self.cobra_mod = load_python_file("legacy_cobra_mod", os.path.join(legacy_root, "cobra"))

    def _configure_modules(self):
        self.user_mod.USER_DB_FILE = self.secure_user_db
        self.cert_mod.USER_DB_FILE = self.legacy_user_db
        self.cert_mod.CERT_DIRECTORY = self.cert_dir
        self.cert_mod.CA_DIRECTORY = self.ca_dir
        self.cert_mod.SERVER_CERT_DIRECTORY = self.server_cert_dir

    def ensure_state(self):
        os.makedirs(self.base_dir, exist_ok=True)
        os.makedirs(self.cert_dir, exist_ok=True)
        os.makedirs(self.ca_dir, exist_ok=True)
        os.makedirs(self.server_cert_dir, exist_ok=True)
        os.makedirs(self.rsa_dir, exist_ok=True)
        os.makedirs(self.vault_dir, exist_ok=True)
        os.makedirs(self.meta_dir, exist_ok=True)
        os.makedirs(self.temp_dir, exist_ok=True)
        if not os.path.exists(self.secure_user_db):
            with open(self.secure_user_db, "w", encoding="utf-8") as handle:
                handle.write("")
        if not os.path.exists(self.legacy_user_db):
            with open(self.legacy_user_db, "w", encoding="utf-8") as handle:
                handle.write("")
        self.cert_mod.ensure_directories()

    def reset_state(self):
        if os.path.exists(self.base_dir):
            shutil.rmtree(self.base_dir)
        self.ensure_state()

    def _rsa_key_path(self, username):
        return os.path.join(self.rsa_dir, f"{username}.json")

    def _vault_cipher_path(self, document_name):
        return os.path.join(self.vault_dir, f"{document_name}.cobra")

    def _vault_plain_path(self, document_name):
        return os.path.join(self.temp_dir, f"{document_name}.plain")

    def _vault_decrypted_path(self, document_name):
        return os.path.join(self.temp_dir, f"{document_name}.decrypted")

    def _vault_meta_plain_path(self, document_name):
        return os.path.join(self.temp_dir, f"{document_name}.meta")

    def _vault_meta_encrypted_path(self, document_name):
        return os.path.join(self.meta_dir, f"{document_name}.meta.enc")

    def _derive_cobra_key(self, password):
        return self.user_mod.sponge_hash(password)[:16]

    def _ciphertext_integrity(self, cipher_path):
        with open(cipher_path, "rb") as handle:
            return self.user_mod.sponge_hash(handle.read().hex())

    def _load_rsa_keys(self, username):
        with open(self._rsa_key_path(username), "r", encoding="utf-8") as handle:
            data = json.load(handle)
        return tuple(data["public_key"]), tuple(data["private_key"])

    def register_user(self, username, password):
        if username in self.user_mod.read_users():
            raise ValueError("Utilisateur deja present dans la base securisee")
        self.user_mod.create_user(username, password)
        if username not in self.cert_mod.read_users():
            self.cert_mod.add_user(username, password)
        public_key, private_key = self.rsa_mod.generate_key_pair(16)
        with open(self._rsa_key_path(username), "w", encoding="utf-8") as handle:
            json.dump(
                {
                    "username": username,
                    "public_key": list(public_key),
                    "private_key": list(private_key),
                },
                handle,
                indent=2,
            )

    def authenticate(self, username, password):
        if not self.user_mod.authenticate_user(username, password):
            return False
        return self.cert_mod.authenticate_session(username, password, 23, 2, 11)

    def issue_certificate(self, username, password):
        ca = self.cert_mod.CertificateAuthority(23, 2, 11)
        certificate = self.cert_mod.generate_certificate(ca, username, 23, 2, 11, password=password)
        return certificate

    def verify_certificate(self, username):
        ca = self.cert_mod.CertificateAuthority(23, 2, 11)
        certificate = self.cert_mod.Certificate.load(username)
        return ca.verify_certificate(certificate)

    def store_text_document(self, username, password, document_name, text):
        plain_path = self._vault_plain_path(document_name)
        with open(plain_path, "w", encoding="utf-8") as handle:
            handle.write(text)
        return self._store_document_from_path(username, password, document_name, plain_path)

    def store_file_document(self, username, password, document_name, source_path):
        return self._store_document_from_path(username, password, document_name, source_path)

    def _store_document_from_path(self, username, password, document_name, source_path):
        if not self.authenticate(username, password):
            raise ValueError("Authentification echouee")
        cipher_path = self._vault_cipher_path(document_name)
        cobra_key = self._derive_cobra_key(password)
        if not self.cobra_mod.process_file(source_path, cipher_path, cobra_key, "encrypt"):
            raise ValueError("Chiffrement Cobra echoue")
        integrity = self._ciphertext_integrity(cipher_path)
        public_key, _ = self._load_rsa_keys(username)
        meta_payload = {
            "owner": username,
            "document_name": document_name,
            "cobra_key": cobra_key,
            "integrity": integrity,
        }
        meta_plain_path = self._vault_meta_plain_path(document_name)
        with open(meta_plain_path, "w", encoding="utf-8") as handle:
            json.dump(meta_payload, handle, indent=2)
        self.rsa_mod.encrypt_rsa(meta_plain_path, public_key)
        encrypted_meta_path = meta_plain_path + ".enc"
        final_meta_path = self._vault_meta_encrypted_path(document_name)
        shutil.move(encrypted_meta_path, final_meta_path)
        return {
            "cipher_path": cipher_path,
            "meta_path": final_meta_path,
            "integrity": integrity,
        }

    def read_document(self, username, password, document_name):
        if not self.authenticate(username, password):
            raise ValueError("Authentification echouee")
        _, private_key = self._load_rsa_keys(username)
        meta_path = self._vault_meta_encrypted_path(document_name)
        cipher_path = self._vault_cipher_path(document_name)
        if not os.path.exists(meta_path):
            raise FileNotFoundError("Metadonnees RSA introuvables")
        if not os.path.exists(cipher_path):
            raise FileNotFoundError("Document chiffre introuvable")
        self.rsa_mod.decrypt_rsa(meta_path, private_key)
        meta_plain_path = meta_path.replace(".enc", ".dec")
        with open(meta_plain_path, "r", encoding="utf-8") as handle:
            meta_payload = json.load(handle)
        integrity = self._ciphertext_integrity(cipher_path)
        if integrity != meta_payload["integrity"]:
            raise ValueError("Echec de verification d'integrite")
        decrypted_path = self._vault_decrypted_path(document_name)
        if not self.cobra_mod.process_file(
            cipher_path,
            decrypted_path,
            meta_payload["cobra_key"],
            "decrypt",
        ):
            raise ValueError("Dechiffrement Cobra echoue")
        with open(decrypted_path, "rb") as handle:
            return handle.read()

    def tamper_document(self, document_name):
        cipher_path = self._vault_cipher_path(document_name)
        if not os.path.exists(cipher_path):
            raise FileNotFoundError("Document chiffre introuvable")
        with open(cipher_path, "r+b") as handle:
            first = handle.read(1)
            if not first:
                raise ValueError("Document vide")
            handle.seek(0)
            handle.write(bytes([first[0] ^ 0x01]))

    def list_users(self):
        return sorted(self.user_mod.read_users().keys())

    def list_documents(self):
        return sorted(
            name[:-6]
            for name in os.listdir(self.vault_dir)
            if name.endswith(".cobra")
        )


def temporary_stack():
    base_dir = tempfile.mkdtemp(prefix="legacy-stack-")
    return LegacyCryptoStack(base_dir=base_dir)
