from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from schemas.user_schema import TokenResponse, UserLogin
from services.user_service import authentifier_utilisateur
from security.jwt import creer_access_token

router = APIRouter(prefix="/auth", tags=["Authentification"])


@router.post("/login", response_model=TokenResponse, status_code=status.HTTP_200_OK)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Authentifie un utilisateur et retourne un token JWT."""
    utilisateur = authentifier_utilisateur(db, credentials.email, credentials.password)
    if not utilisateur:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe invalide",
        )
    access_token = creer_access_token(utilisateur.email)
    return {"access_token": access_token, "token_type": "bearer"}