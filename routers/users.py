from fastapi import APIRouter, status, Depends
from sqlalchemy.orm import Session
from database import get_db
from services.user_service import verifier_email, creer_utilisateur
from schemas.user_schema import UserCreate, UserResponse, CompleteProfile
from security.dependencies import (
    get_current_user,
    get_current_user_for_profile_completion,
)
from security.jwt import creer_access_token
from exceptions.user_exceptions import EmailAlreadyExistsError, InvalidEmailError

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/verifier-email")
def verifier_disponibilite_email(email: str, db: Session = Depends(get_db)):
    """Vérifie si un email est disponible pour l'inscription."""
    try:
        verifier_email(db, email)
        est_disponible = True
    except (EmailAlreadyExistsError, InvalidEmailError):
        est_disponible = False
    return {
        "email": email,
        "disponible": est_disponible
    }


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
def enregister(user: UserCreate, db: Session = Depends(get_db)):
    """Crée un nouvel utilisateur."""
    return creer_utilisateur(db, user)

@router.get("/me", response_model=UserResponse)
def mon_profil(utilisateur = Depends(get_current_user)):
    """Récupère les informations du profil de l'utilisateur connecté."""
    return utilisateur


@router.post("/me/complete-profile")
def completer_profil(
    data: CompleteProfile,
    utilisateur=Depends(get_current_user_for_profile_completion),
    db: Session = Depends(get_db),
):
    """Finalise le profil (âge, bio) — requis pour les comptes OAuth.

    Retourne un nouveau JWT à portée complète.
    """
    utilisateur.age = data.age
    if data.bio is not None:
        utilisateur.bio = data.bio
    db.commit()

    access_token = creer_access_token(utilisateur.email, scope="full")

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": UserResponse.model_validate(utilisateur),
    }