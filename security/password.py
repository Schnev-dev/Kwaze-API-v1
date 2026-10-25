import __main__
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

ph = PasswordHasher()


def hash_password(password: str) -> str:
    return ph.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        ph.verify(hashed_password, plain_password)
        return True
    except (VerifyMismatchError, InvalidHashError):
        return False
  

if __name__ == "__main__":
    hash_stocke = hash_password("Kwaze2026!")

    print(verify_password("Kwaze2026!", hash_stocke))
    print(verify_password("MauvaisPassword", hash_stocke))