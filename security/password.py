import __main__
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

ph = PasswordHasher()


def hash_password(password: str) -> str:
    """Hash motdpasse avec Argon2."""
    return ph.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Vérifie si le mot de passe en clair correspond au mot de passe haché."""
    try:
        ph.verify(hashed_password, plain_password)
        return True
    except (VerifyMismatchError, InvalidHashError):
        return False
  

if __name__ == "__main__":
    hash_stocke = hash_password("Kwaze2026!")

    print(verify_password("Kwaze2026!", hash_stocke))
    print(verify_password("MauvaisPassword", hash_stocke))