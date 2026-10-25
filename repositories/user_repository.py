utilisateurs = {
    "alex@gmail.com": {
        "name": "Alex",
        "age": 25
    }
}

def chercher_par_email(email: str):
    return utilisateurs.get(email)


def enregistrer_utilisateur(user: dict):
    utilisateurs[user["email"]] = user
    return user