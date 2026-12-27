from sqlalchemy import select
from sqlalchemy.orm import Session
from models.user import User


def chercher_par_email(db: Session, email: str) -> User | None:
    statement = select(User).where(User.email == email)
    return db.scalar(statement)


def enregistrer_utilisateur(db: Session, user: User) -> User:
    db.add(user)
    db.flush()
    return user

