import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database import SessionLocal
from repositories.user_repository import chercher_par_email

with SessionLocal() as db:
    utilisateur = chercher_par_email(
        db,
        "test@example.com"
    )

    if utilisateur is None:
        print("Aucun utilisateur trouvé")
    else:
        print("Utilisateur trouvé :", utilisateur.email)

