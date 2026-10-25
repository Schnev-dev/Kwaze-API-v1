from security.password import verify_password, hash_password
from repositories.user_repository import chercher_par_email, enregistrer_utilisateur
from schemas.user_schema import UserCreate

def verifier_email(email: str):
    utilisateur = chercher_par_email(email)
    if utilisateur is not None:
        return False
    elif email.lower().endswith("@temp.com"):
        return False
    else:
        return True


def creer_utilisateur(user: UserCreate):
    if not verifier_email(user.email):
        raise ValueError("Email invalide ou déja enregistré")
    user_dict = user.model_dump(exclude={"password"})
    user_dict["password_hash"] = hash_password(user.password)
    return enregistrer_utilisateur(user_dict)


def authentifier_utilisateur(email: str, password: str):
    utilisateur = chercher_par_email(email)

    if utilisateur is None:
        return None

    hash_stocke = utilisateur["password_hash"]

    if verify_password(password, hash_stocke):
        return utilisateur
    else:
        return None


    
     