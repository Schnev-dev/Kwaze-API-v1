from fastapi import APIRouter, HTTPException, status
from services.user_service import verifier_email, creer_utilisateur
from schemas.user_schema import UserCreate, UserResponse

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/verifier-email")
def verifier_disponibilite_email(email: str):
    est_disponible = verifier_email(email)
    return {
        "email": email,
        "disponible": est_disponible
    }


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
def enregister(user: UserCreate):
    try:
        utilisateur = creer_utilisateur(user)
        return utilisateur
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))