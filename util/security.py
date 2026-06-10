import hashlib
import hmac
import os

ALGORITHM = "pbkdf2_sha256"
ITERATIONS = 260000


def hash_password(password: str) -> str:
    """Gera hash seguro usando PBKDF2, sem depender de bibliotecas externas."""
    salt = os.urandom(12).hex()
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), ITERATIONS)
    return f"{ALGORITHM}${ITERATIONS}${salt}${digest.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    """Compara a senha digitada com o hash salvo no banco."""
    try:
        algorithm, iterations, salt, digest_hex = encoded.split("$", 3)
        if algorithm != ALGORITHM:
            return False
        new_digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            int(iterations),
        ).hex()
        return hmac.compare_digest(new_digest, digest_hex)
    except Exception:
        return False
