import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import text
from database import engine

try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_user, current_database()")
        )
        print("Connexion réussie :", result.fetchone())

except Exception as error:
    print("Erreur de connexion :", error)