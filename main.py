from fastapi import FastAPI
import models
from exceptions.handlers import register_exception_handlers
from routers.users import router as users_router
from routers.auth import router as auth_router
from routers.admin import router as admin_router
from routers.oauth import router as oauth_router

import os

from dotenv import load_dotenv
from starlette.middleware.sessions import SessionMiddleware
load_dotenv()

description = """
API for a dating app.

Users
Registration and email availability verification.

Authentication
Login and JWT token issuance.
Access to protected routes with valid tokens.
Protected routes require a valid JWT token in the Authorization header.
"""

tags_metadata = [
    {
        "name": "Users",
        "description": "Création de comptes et vérification de disponibilité d'email.",
    },
    {
        "name": "Authentification",
        "description": "Connexion et tokens d'accès.",
    },
]

app = FastAPI(
    title="Kwaze API",
    description="API for a dating app",
    version="1.0.0",
    contact={
        "name": "Kwaze",
        "url": "https://kwaze.com",
        "email": "schnevthompson@proton.me",
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    },
    terms_of_service="https://kwaze.com/terms",
    openapi_tags=tags_metadata,
)

app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ["SESSION_SECRET_KEY"],
    session_cookie="kwaze_session",
    max_age=600,
    same_site="lax",
    https_only=False,
)

register_exception_handlers(app)

app.include_router(users_router)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(oauth_router)
