from sqlalchemy import select
from sqlalchemy.orm import Session

from models.auth_identity import AuthIdentity


def chercher_identite(
    db: Session,
    issuer: str,
    subject: str
) -> AuthIdentity | None:
    statement = select(AuthIdentity).where(
        AuthIdentity.issuer == issuer,
        AuthIdentity.subject == subject
    )
    return db.scalar(statement)


def chercher_identites_par_user(
    db: Session,
    user_id: int
) -> list[AuthIdentity]:
    statement = select(AuthIdentity).where(
        AuthIdentity.user_id == user_id
    )
    return list(db.scalars(statement))


def enregistrer_identite(
    db: Session,
    identity: AuthIdentity
) -> AuthIdentity:
    db.add(identity)
    db.flush()
    return identity
