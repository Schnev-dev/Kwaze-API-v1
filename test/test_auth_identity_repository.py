from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from models.auth_identity import AuthIdentity
from models.user import User
from repositories.auth_identity_repository import (
    chercher_identite,
    chercher_identites_par_user,
    enregistrer_identite,
)

ISSUER = "https://accounts.google.com"


def _creer_user(db, email: str | None = None) -> User:
    user = User(
        name="Test User",
        email=email or f"test-{uuid4().hex[:8]}@example.com",
        age=25,
        password_hash=None,
        role="user",
    )
    db.add(user)
    db.flush()
    return user


def _creer_identite(db, user: User, subject: str | None = None) -> AuthIdentity:
    identity = AuthIdentity(
        user_id=user.id,
        provider="google",
        issuer=ISSUER,
        subject=subject or f"sub-{uuid4().hex[:8]}",
    )
    return enregistrer_identite(db, identity)


def test_database_connection(db_session):
    result = db_session.scalar(
        text("SELECT 1")
    )

    assert result == 1


def test_database_isolation(db_session):
    database_name = db_session.scalar(
        text("SELECT current_database()")
    )

    assert database_name == "kwazeapi_test_db"


def test_enregistrer_et_chercher_identite(db_session):
    user = _creer_user(db_session)
    identity = _creer_identite(db_session, user, subject="sub-abc")

    assert identity.id is not None

    trouve = chercher_identite(db_session, ISSUER, "sub-abc")

    assert trouve is not None
    assert trouve.id == identity.id
    assert trouve.user_id == user.id
    assert trouve.provider == "google"


def test_chercher_identite_inconnue(db_session):
    trouve = chercher_identite(db_session, ISSUER, "sub-inexistant")

    assert trouve is None


def test_unicite_issuer_subject(db_session):
    user1 = _creer_user(db_session)
    user2 = _creer_user(db_session)
    _creer_identite(db_session, user1, subject="sub-unique")

    with pytest.raises(IntegrityError):
        _creer_identite(db_session, user2, subject="sub-unique")

    db_session.rollback()


def test_chercher_identites_par_user(db_session):
    user = _creer_user(db_session)
    _creer_identite(db_session, user)
    _creer_identite(db_session, user)

    identites = chercher_identites_par_user(db_session, user.id)

    assert len(identites) == 2
    assert all(i.user_id == user.id for i in identites)