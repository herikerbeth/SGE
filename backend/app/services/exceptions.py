class DomainError(Exception):
    """Base exception for domain and business rule errors."""


class NotFoundError(DomainError):
    """Raised when a requested resource does not exist."""


class ConflictError(DomainError):
    """Raised when an operation conflicts with uniqueness or integrity rules."""