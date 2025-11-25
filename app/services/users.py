from typing import List

import db
from app.domain.models import User
from app.domain.errors import DomainError, NotFound


class UsersService:
    """Admin-only operations for managing users."""

    def list_users(self) -> List[User]:
        return list(db.users.values())

    def create_user(
        self,
        first_name: str,
        last_name: str,
        username: str,
        password: str,
        balance: float,
        is_admin: bool = False,
    ) -> None:
        if username in db.users:
            raise DomainError("Username already exists.")

        user = User(
            first_name=first_name,
            last_name=last_name,
            username=username,
            password=password,
            balance=float(balance),
            is_admin=is_admin,
        )
        db.add_user(user)

    def delete_user(self, username: str) -> None:
        if username not in db.users:
            raise NotFound("User does not exist.")

        if username == "admin":
            raise DomainError("Cannot delete the admin user.")

        if db.get_user_portfolios(username):
            raise DomainError(
                "User has existing portfolios. Delete all portfolios first."
            )

        db.remove_user(username)
