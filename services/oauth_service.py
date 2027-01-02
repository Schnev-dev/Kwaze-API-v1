from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from exceptions.user_exceptions import AccountLinkingRequiredError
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


def _exiger_liaison_si_email_existe(db: Session, email: str) -> None:
    """
    Un email déjà enregistré ne suffit pas à lier un compte OAuth.
    L'utilisateur doit d'abord s'authentifier avec son compte Kwaze.
    """
    if chercher_par_email(db, email) is not None:
        raise AccountLinkingRequiredError(
            "Un compte existe déjà avec cet email. "
            "Connectez-vous à votre compte Kwaze pour lier Google."
        )


def traiter_login_google(db: Session, claims: GoogleClaims) -> tuple[User, bool]:
    """
    Authentifie un utilisateur via les claims Google validés.

    - Identité connue (issuer + subject) -> utilisateur existant
    - Identité inconnue + email libre -> création d'un compte
      (profil incomplet : âge à renseigner)
    - Identité inconnue + email déjà pris -> AccountLinkingRequiredError

    Retourne (utilisateur, compte_cree).
    """
    identite = chercher_identite(db, claims.iss, claims.sub)
    if identite is not None:
        return identite.user, False

    _exiger_liaison_si_email_existe(db, claims.email)

    user = User(
        name=claims.name or claims.email.split("@")[0],
        email=claims.email,
        age=None,
        bio=None,
        password_hash=None,
        role="user",
    )
    db.add(user)

    try:
        db.flush()
        _lier_identite(db, user, claims)
        db.commit()
    except IntegrityError:
        db.rollback()

        # Course possible : un autre processus a créé l'identité ou le user
        identite = chercher_identite(db, claims.iss, claims.sub)
        if identite is not None:
            return identite.user, False

        _exiger_liaison_si_email_existe(db, claims.email)
        raise

    return user, True
