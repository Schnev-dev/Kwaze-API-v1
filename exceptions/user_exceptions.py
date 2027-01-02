class KwazeException(Exception):
    """Exception de base pour les erreurs métier de l'API."""

    code = "INTERNAL_ERROR"
    status_code = 500

    def __init__(self, message: str = "Une erreur est survenue"):
        super().__init__(message)


class EmailAlreadyExistsError(KwazeException):
    code = "EMAIL_ALREADY_EXISTS"
    status_code = 409


class InvalidEmailError(KwazeException):
    code = "INVALID_EMAIL"
    status_code = 422


class AccountLinkingRequiredError(KwazeException):
    code = "ACCOUNT_LINKING_REQUIRED"
    status_code = 409
