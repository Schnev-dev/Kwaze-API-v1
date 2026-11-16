import json
import os

FICHIER_UTILISATEURS = os.path.join(os.path.dirname(__file__), "..", "users.json")


def _charger_utilisateurs() -> dict:
    if not os.path.exists(FICHIER_UTILISATEURS):
        return {}
    with open(FICHIER_UTILISATEURS, "r", encoding="utf-8") as f:
        return json.load(f)


def _sauvegarder_utilisateurs(utilisateurs: dict):
    with open(FICHIER_UTILISATEURS, "w", encoding="utf-8") as f:
        json.dump(utilisateurs, f, ensure_ascii=False, indent=2)


utilisateurs: dict[str, dict] = _charger_utilisateurs()


def chercher_par_email(email: str):
    return utilisateurs.get(email)


def enregistrer_utilisateur(user: dict):
    utilisateurs[user["email"]] = user
    _sauvegarder_utilisateurs(utilisateurs)
    return user
