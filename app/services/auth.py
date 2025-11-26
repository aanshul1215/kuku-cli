from typing import Optional

from app.db.session import get_session
from app.domain.orm import User
from app.domain.errors import AuthError

_current_user_id: Optional[int] = None


class AuthService:

    @staticmethod
    def login(username: str, password: str) -> User:
        global _current_user_id

        session = get_session()
        try:
            user = session.query(User).filter_by(username=username).first()
            if user is None or user.password != password:
                raise AuthError("Invalid username or password.")
            _current_user_id = user.id
            return user
        finally:
            session.close()

    @staticmethod
    def logout() -> None:
        global _current_user_id
        _current_user_id = None

    @staticmethod
    def get_current_user() -> User:
        global _current_user_id

        if _current_user_id is None:
            raise AuthError("No user is currently logged in.")

        session = get_session()
        try:
            user = session.get(User, _current_user_id)
            if user is None:
                raise AuthError("Current user does not exist anymore.")
            return user
        finally:
            session.close()

    @staticmethod
    def require_admin(user: User) -> None:
        if not user.is_admin:
            raise AuthError("You are not authorized to perform this action.")