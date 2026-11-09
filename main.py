from fastapi import FastAPI
from routers.users import router as users_router
from routers.auth import router as auth_router
from routers.admin import router as admin_router

description = """
API pour une application de rencontre.

## Utilisateurs
Inscription et vérification de disponibilité d'email.

## Authentification
Connexion et émission de tokens JWT.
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
    description=description,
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

app.include_router(users_router)
app.include_router(auth_router)
app.include_router(admin_router)