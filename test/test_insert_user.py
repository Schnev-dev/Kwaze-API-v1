import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database import SessionLocal
from models.user import User
from repositories.user_repository import (
    chercher_par_email,
    enregistrer_utilisateur,
)
from security.password import hash_password


def test_insertion():
    email = "jean.test@example.com"

    with SessionLocal() as db:
        if chercher_par_email(db, email) is not None:
            print("Utilisateur déjà enregistré")
            return

        user = User(
            name="Jean Test",
            email=email,
            age=25,
            bio="Compte fictif pour tester Kwaze",
            password_hash=hash_password("MotDePasseTest123!"),
            role="user",
        )

        utilisateur = enregistrer_utilisateur(db, user)
        db.commit()

        print("Utilisateur enregistré !")
        print("ID :", utilisateur.id)
        print("Email :", utilisateur.email)


if __name__ == "__main__":
    test_insertion()