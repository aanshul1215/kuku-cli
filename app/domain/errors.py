class DomainError(Exception):
    """Business-rule violation (e.g., insufficient balance, invalid operation)."""
    pass


class AuthError(Exception):
    """Authentication / authorization related errors."""
    pass


class NotFound(DomainError):
    """Raised when a requested entity cannot be found."""
    pass
