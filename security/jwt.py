import os
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv

load_dotenv()

ALGORITHM = "HS256"
SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY manquante dans les variables d'environnement")


def creer_access_token(email: str, scope: str = "full") -> str:
    """
    Crée un access token JWT pour l'utilisateur.
    scope="profile:incomplete" limite l'accès à la finalisation du profil.
    """
    expiration = datetime.now(timezone.utc) + timedelta(minutes=30)
    payload = {
        "sub": email,
        "scope": scope,
        "exp": expiration,
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def verifier_access_token(token: str):
    """
    Vérifie un access token JWT.
    """
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        return payload

    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None