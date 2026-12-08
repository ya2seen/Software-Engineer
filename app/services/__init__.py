"""SERVICE layer (Facade): all business rules live here.

Controllers call these functions and never touch the database directly, so every
rule is written once and is easy to unit-test.
"""


class QueueError(Exception):
    """A business rule stopped the action. `category` is the Bootstrap alert colour."""

    def __init__(self, message: str, category: str = "warning"):
        super().__init__(message)
        self.category = category


class AccessDenied(Exception):
    """The user is logged in but not allowed to do this (shown as HTTP 403)."""


class ValidationError(Exception):
    """Form input is invalid (used by the admin functions)."""
