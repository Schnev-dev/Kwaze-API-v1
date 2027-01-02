from uuid import uuid4

import pytest
from pydantic import ValidationError

from exceptions.user_exceptions import AccountLinkingRequiredError
from models.user import User
from repositories.auth_identity_repository import chercher_identite
from schemas.oauth import GoogleClaims
from security.jwt import creer_access_token, verifier_access_token
from services.oauth_service import traiter_login_google

ISSUER = "https://accounts.google.com"


def _claims(email: str | None = None, sub: str | None = None, name: str = "Google User") -> GoogleClaims:
    return GoogleClaims.model_validate({
        "iss": "accounts.google.com",  # forme non normalisée -> validée par le schéma
        "sub": sub or f"sub-{uuid4().hex[:8]}",
        "email": email or f"oauth-{uuid4().hex[:8]}@example.com",
        "email_verified": True,
        "name": name,
    })


def test_login_google_cree_utilisateur(db_session):
    claims = _claims()

    user, compte_cree = traiter_login_google(db_session, claims)

    assert compte_cree is True
    assert user.email == claims.email
    assert user.password_hash is None
    assert user.role == "user"
    # Âge non fourni par Google : profil incomplet à finaliser
    assert user.age is None

    identite = chercher_identite(db_session, claims.iss, claims.sub)
    assert identite is not None
    assert identite.user_id == user.id
    assert identite.provider == "google"


def test_login_google_identite_connue(db_session):
    claims = _claims()
    user1, _ = traiter_login_google(db_session, claims)

    user2, compte_cree = traiter_login_google(db_session, claims)

    assert compte_cree is False
    assert user2.id == user1.id


def test_login_google_email_existant_exige_liaison(db_session):
    """Un email déjà pris ne doit PAS être lié automatiquement."""
    email = f"existant-{uuid4().hex[:8]}@example.com"
    user_local = User(
        name="Local User",
        email=email,
        age=30,
        password_hash="hash-existant",
        role="user",
    )
    db_session.add(user_local)
    db_session.flush()

    claims = _claims(email=email)

    with pytest.raises(AccountLinkingRequiredError):
        traiter_login_google(db_session, claims)

    # Aucune identité ne doit avoir été créée
    db_session.rollback()
    assert chercher_identite(db_session, claims.iss, claims.sub) is None


def test_login_google_autre_compte_google_meme_email(db_session):
    """Un second compte Google avec un email déjà pris est aussi refusé."""
    claims1 = _claims()
    traiter_login_google(db_session, claims1)

    claims2 = _claims(email=claims1.email, sub=f"sub-{uuid4().hex[:8]}")

    with pytest.raises(AccountLinkingRequiredError):
        traiter_login_google(db_session, claims2)


def test_login_google_rejoue_apres_creation(db_session):
    claims = _claims()

    user1, _ = traiter_login_google(db_session, claims)
    user2, compte_cree = traiter_login_google(db_session, claims)

    assert compte_cree is False
    assert user2.id == user1.id


def test_claims_invalides_rejetes():
    with pytest.raises(ValidationError):
        GoogleClaims.model_validate({
            "iss": "https://evil.com",
            "sub": "123",
            "email": "a@b.com",
            "email_verified": True,
        })


def test_jwt_pour_utilisateur_oauth(db_session):
    claims = _claims()
    user, _ = traiter_login_google(db_session, claims)

    token = creer_access_token(user.email)
    payload = verifier_access_token(token)

    assert payload is not None
    assert payload["sub"] == user.email
    assert payload["scope"] == "full"


def test_jwt_scope_incomplete(db_session):
    claims = _claims()
    user, _ = traiter_login_google(db_session, claims)

    token = creer_access_token(user.email, scope="profile:incomplete")
    payload = verifier_access_token(token)

    assert payload is not None
    assert payload["scope"] == "profile:incomplete"
