from security.password import verify_password, hash_password
from repositories.user_repository import chercher_par_email, enregistrer_utilisateur
from schemas.user_schema import UserCreate
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from models.user import User
from exceptions.user_exceptions import EmailAlreadyExistsError, InvalidEmailError

def verifier_email(db: Session, email: str) -> None:
    """Vérifie si un email est valide et disponible pour l'inscription."""
    if email.lower().endswith("@temp.com"):
        raise InvalidEmailError("Domaine d'email interdit")

    utilisateur = chercher_par_email(db, email)
    if utilisateur is not None:
        raise EmailAlreadyExistsError(
            "Un utilisateur avec cet e-mail existe déjà"
        )


def creer_utilisateur(db: Session, user: UserCreate) -> User:
    """Crée un nouvel utilisateur après avoir vérifié la disponibilité de l'email."""
    try:
        verifier_email(db, user.email)

        user_data = user.model_dump(exclude={"password"})
        user_data["password_hash"] = hash_password(user.password)
        user_data["role"] = "user"
        nouvel_utilisateur = User(**user_data)

        enregistrer_utilisateur(db, nouvel_utilisateur)
        db.commit()
        return nouvel_utilisateur
    except IntegrityError as exc:
        db.rollback()

        driver_error = exc.orig
        sqlstate = getattr(driver_error, "sqlstate", None) or getattr(
            driver_error, "pgcode", None
        )
        diagnostics = getattr(driver_error, "diag", None)
        constraint_name = getattr(diagnostics, "constraint_name", None)

        if (
            sqlstate == "23505" 
            and constraint_name == "users_email_key"
        ):
            raise EmailAlreadyExistsError(
                "Un utilisateur avec cet e-mail existe déjà"
            ) from exc
        raise
    except Exception:
        db.rollback()
        raise


# Récupère un utilisateur par son email
def get_utilisateur_by_email(db: Session, email: str) -> User | None:
    return chercher_par_email(db, email)

# Authentifie un utilisateur en vérifiant son email et son mot de passe
def authentifier_utilisateur(db: Session, email: str, password: str) -> User | None:
    utilisateur = chercher_par_email(db, email)

    if utilisateur is None:
        return None

    hash_stocke = utilisateur.password_hash
    if not hash_stocke:
        return None

    if verify_password(password, hash_stocke):
        return utilisateur
    return None


    
     