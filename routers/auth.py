from schemas.user_schema import UserResponse
from fastapi import APIRouter, HTTPException, status
from schemas.user_schema import UserLogin
from services.user_service import authentifier_utilisateur

router = APIRouter(prefix="/auth", tags=["Authentification"])

@router.post("/login", response_model=UserResponse, status_code=status.HTTP_200_OK)
def login(credentials: UserLogin):
    """Autentifie un utilisateur"""
    utilisateur = authentifier_utilisateur(credentials.email, credentials.password)
    if not utilisateur:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Email ou mot de passe invalide")
    return UserResponse.model_validate(utilisateur)