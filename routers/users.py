from fastapi import APIRouter, HTTPException, status, Depends
from services.user_service import verifier_email, creer_utilisateur
from schemas.user_schema import UserCreate, UserResponse
from security.dependencies import get_current_user

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/verifier-email")
def verifier_disponibilite_email(email: str):
    """Vérifie si un email est disponible pour l'inscription."""
    est_disponible = verifier_email(email)
    return {
        "email": email,
        "disponible": est_disponible
    }


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
def enregister(user: UserCreate):
    """Crée un nouvel utilisateur."""
    try:
        utilisateur = creer_utilisateur(user)
        return utilisateur
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))

@router.get("/me", response_model=UserResponse)
def mon_profil(utilisateur = Depends(get_current_user)):
    """Récupère les informations du profil de l'utilisateur connecté."""
    return utilisateur