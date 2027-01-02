"""Simule des inscriptions concurrentes avec le même email.

Lance d'abord le serveur :  uvicorn main:app --reload
Puis :  python test_concurrent_signup.py
"""

import json
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed

URL = "http://localhost:8000/users/"
EMAIL = "concurrent@test.com"
NB_REQUETES = 10


def inscription(i: int) -> tuple[int, str]:
    payload = json.dumps({
        "name": f"User {i}",
        "email": EMAIL,
        "age": 25,
        "password": "motdepasse123",
        "bio": None,
    }).encode()

    req = urllib.request.Request(
        URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, resp.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def main():
    with ThreadPoolExecutor(max_workers=NB_REQUETES) as pool:
        futures = [pool.submit(inscription, i) for i in range(NB_REQUETES)]
        resultats = [f.result() for f in as_completed(futures)]

    for status, body in sorted(resultats):
        print(f"{status}  {body[:120]}")

    succes = sum(1 for s, _ in resultats if s == 201)
    conflits = sum(1 for s, _ in resultats if s == 409)
    print(f"\n=> {succes} création(s), {conflits} conflit(s) 409")


if __name__ == "__main__":
    main()
