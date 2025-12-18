# app/services/auth.py

from app.domain.orm import User
from app.domain.errors import AuthError


class AuthService:
    """
    Authentication helpers.

    NOTE:
    - No login/logout
    - No session state
    - Web client must pass user explicitly
    """

    @staticmethod
    def require_admin(user: User) -> None:
        if not user.is_admin:
            raise AuthError("You are not authorized to perform this action.")
