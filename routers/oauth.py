import os
from authlib.integrations.base_client.errors import OAuthError
from fastapi import APIRouter, Request, HTTPException, status
from starlette.responses import RedirectResponse

from pydantic import ValidationError
from sqlalchemy.orm import Session
from fastapi import Depends

from database import get_db
from schemas.oauth import GoogleClaims
from schemas.user_schema import TokenResponse
from security.jwt import creer_access_token
from security.oauth import oauth
from services.oauth_service import traiter_login_google



router = APIRouter(
    prefix="/auth",
    tags=["OAuth"]
)


@router.get("/google/login")
async def google_login(
    request: Request) -> RedirectResponse:

    redirect_uri = os.environ["GOOGLE_REDIRECT_URI"]
    return await oauth.google.authorize_redirect(
        request,
        redirect_uri
    )

@router.get("/google/callback", response_model=TokenResponse)
async def google_callback(request: Request, db: Session = Depends(get_db)):

    try:
        token = await oauth.google.authorize_access_token(
            request
        )

    except OAuthError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Google authentication failed"
        )

    user_info = token.get("userinfo")

    if not user_info:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google identity could not be verified"
        )

    try:
        claims = GoogleClaims.model_validate(user_info)

    except ValidationError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Google identity claims"
        )

    utilisateur, compte_cree = traiter_login_google(db, claims)

    scope = "profile:incomplete" if utilisateur.age is None else "full"
    access_token = creer_access_token(utilisateur.email, scope=scope)

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "compte_cree": compte_cree,
    }

    
    