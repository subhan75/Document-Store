"""Custom exceptions for document store"""


class AppError(Exception):
    """Base exception for all app errors"""
    pass


class NotFoundError(AppError):
    """Raised when a document is not found"""
    pass


class ValidationError(AppError):
    """Raised when data validation fails"""
    pass


class ExternalServiceError(AppError):
    """Raised when external resource (file, API) fails"""
    pass
