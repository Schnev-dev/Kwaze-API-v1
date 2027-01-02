from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from database import get_db
from security.jwt import verifier_access_token
from services.user_service import get_utilisateur_by_email

security = HTTPBearer(auto_error=False)


def _get_user_from_token(
    credentials: HTTPAuthorizationCredentials | None,
    db: Session,
):
    """Vérifie le JWT et retourne l'utilisateur, sans contrôle de profil."""
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token d'authentification manquant",
        )

    payload = verifier_access_token(credentials.credentials)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token d'authentification invalide ou expiré",
        )

    email = payload.get("sub")
    if email is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email manquant",
        )

    utilisateur = get_utilisateur_by_email(db, email)
    if utilisateur is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Utilisateur non trouvé",
        )

    return utilisateur, payload


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    """Vérifie le token et exige un profil complet (âge renseigné)."""
    utilisateur, payload = _get_user_from_token(credentials, db)

    if payload.get("scope") == "profile:incomplete" or utilisateur.age is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "error": "PROFILE_INCOMPLETE",
                "message": "Vous devez compléter votre profil avant d'accéder à cette route",
            },
        )

    return utilisateur


def get_current_user_for_profile_completion(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    """Dépendance dédiée à la finalisation de profil.

    N'accepte que les tokens avec scope "profile:incomplete".
    """
    utilisateur, payload = _get_user_from_token(credentials, db)

    if payload.get("scope") != "profile:incomplete":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Ce token ne permet que la finalisation du profil",
        )

    return utilisateur

def require_admin(utilisateur = Depends(get_current_user)):
    """Vérifie si l'utilisateur est un administrateur."""
    if utilisateur.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès refusé: privilèges d'administrateur requis",
        )
    return utilisateur