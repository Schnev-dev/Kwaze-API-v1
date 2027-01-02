import pytest

from pydantic import ValidationError
from schemas.oauth import GoogleClaims


@pytest.fixture
def valid_claims():
    return {
        "iss": "https://accounts.google.com",
        "sub": "123456789",
        "email": "user@example.com",
        "email_verified": True,
        "name": "Test User",
    }

def test_valid_issuer(valid_claims):
    claims = GoogleClaims(**valid_claims)

    assert claims.iss == "https://accounts.google.com"

def test_normalize_issuer(valid_claims):
    valid_claims["iss"] = "accounts.google.com"

    claims = GoogleClaims(**valid_claims)

    assert claims.iss == "https://accounts.google.com"

def test_invalid_issuer(valid_claims):
    valid_claims["iss"] = "https://fake.example.com"

    with pytest.raises(ValidationError):
        GoogleClaims(**valid_claims)

def test_empty_subject(valid_claims):
    valid_claims["sub"] = ""

    with pytest.raises(ValidationError):
        GoogleClaims(**valid_claims)

def test_invalid_email(valid_claims):
    valid_claims["email"] = "invalid-email"

    with pytest.raises(ValidationError):
        GoogleClaims(**valid_claims)

def test_unverified_email(valid_claims):
    valid_claims["email_verified"] = False

    with pytest.raises(ValidationError):
        GoogleClaims(**valid_claims)

def test_invalid_boolean(valid_claims):
    valid_claims["email_verified"] = "true"

    with pytest.raises(ValidationError):
        GoogleClaims(**valid_claims)

def test_missing_name(valid_claims):
    valid_claims.pop("name")

    claims = GoogleClaims(**valid_claims)

    assert claims.name is None