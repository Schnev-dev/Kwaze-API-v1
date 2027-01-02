from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from exceptions.user_exceptions import EmailAlreadyExistsError
from models.auth_identity import AuthIdentity
from models.user import User
from repositories.auth_identity_repository import (
    chercher_identite,
    enregistrer_identite,
)
from repositories.user_repository import chercher_par_email
from schemas.oauth import GoogleClaims

PROVIDER_GOOGLE = "google"


def _lier_identite(db: Session, user: User, claims: GoogleClaims) -> AuthIdentity:
    identity = AuthIdentity(
        user_id=user.id,
        provider=PROVIDER_GOOGLE,
        issuer=claims.iss,
        subject=claims.sub,
    )
    return enregistrer_identite(db, identity)


def traiter_login_google(db: Session, claims: GoogleClaims) -> tuple[User, bool]:
    """
    Authentifie un utilisateur via les claims Google validés.

    - Identité connue (issuer + subject) -> utilisateur existant
    - Email connu -> liaison du compte Google à l'utilisateur existant
    - Sinon -> création d'un nouvel utilisateur + identité

    Retourne (utilisateur, compte_cree).
    """
    identite = chercher_identite(db, claims.iss, claims.sub)
    if identite is not None:
        return identite.user, False

    user = chercher_par_email(db, claims.email)
    compte_cree = False

    if user is None:
        user = User(
            name=claims.name or claims.email.split("@")[0],
            email=claims.email,
            age=18,
            bio=None,
            password_hash=None,
            role="user",
        )
        db.add(user)
        compte_cree = True

    try:
        db.flush()
        _lier_identite(db, user, claims)
        db.commit()
    except IntegrityError:
        db.rollback()

        # Course possible : un autre processus a créé le user ou l'identité
        identite = chercher_identite(db, claims.iss, claims.sub)
        if identite is not None:
            return identite.user, False

        user = chercher_par_email(db, claims.email)
        if user is None:
            raise EmailAlreadyExistsError(
                "Conflit lors de la création du compte"
            )

        _lier_identite(db, user, claims)
        db.commit()
        compte_cree = False

    return user, compte_cree
