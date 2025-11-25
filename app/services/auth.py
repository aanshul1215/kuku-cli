from typing import Optional

import db
from app.domain.models import User
from app.domain.errors import AuthError


class AuthService:
    """Handles login/logout and current user context."""

    def login(self, username: str, password: str) -> None:
        try:
            user: User = db.get_user(username)
        except KeyError as exc:
            raise AuthError("Invalid username or password.") from exc

        if user.password != password:
            raise AuthError("Invalid username or password.")

        db.logged_in_user = user

    def logout(self) -> None:
        db.logged_in_user = None

    def current_user(self) -> Optional[User]:
        return db.logged_in_user

    def require_logged_in(self) -> User:
        user = self.current_user()
        if user is None:
            raise AuthError("You must be logged in.")
        return user

    def require_admin(self) -> User:
        user = self.require_logged_in()
        if not user.is_admin:
            raise AuthError("You are not authorized to access this menu.")
        return user