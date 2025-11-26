from app.db.connections import SessionLocal
from app.domain.orm import User

class UsersService:

    @staticmethod
    def create_user(first_name, last_name, username, password, balance=0.0, is_admin=False):
        """
        Creates a new user in the DB.
        Beginner-friendly: no fancy patterns, simple SQLAlchemy session handling.
        """
        session = SessionLocal()
        try:
            # Check if username already exists
            existing = session.query(User).filter_by(username=username).first()
            if existing:
                return None  # Caller should handle the error

            new_user = User(
                first_name=first_name,
                last_name=last_name,
                username=username,
                password=password,
                balance=balance,
                is_admin=is_admin
            )

            session.add(new_user)
            session.commit()
            session.refresh(new_user)
            return new_user

        finally:
            session.close()

    @staticmethod
    def get_user_by_username(username):
        """
        Returns a User object or None.
        """
        session = SessionLocal()
        try:
            return session.query(User).filter_by(username=username).first()
        finally:
            session.close()

    @staticmethod
    def get_all_users():
        """
        Returns a list of all users.
        """
        session = SessionLocal()
        try:
            return session.query(User).all()
        finally:
            session.close()

    @staticmethod
    def update_user_balance(user_id, new_balance):
        """
        Updates balance for a user.
        """
        session = SessionLocal()
        try:
            user = session.query(User).filter_by(id=user_id).first()
            if not user:
                return None

            user.balance = new_balance
            session.commit()
            session.refresh(user)
            return user

        finally:
            session.close()

from app.services.users import UsersService


def test_create_user_success():
    UsersService.create_user(
        "Bob", "Smith", "bob", "bob123", balance=2000
    )
    user = UsersService.get_user_by_username("bob")
    assert user is not None
    assert user.username == "bob"
    assert user.balance == 2000


def test_create_user_duplicate_username():
    UsersService.create_user("Alice", "A", "alice", "pass", 100)

    result = UsersService.create_user("Alice2", "B", "alice", "pass2", 200)

    # service might return None or False on duplicate username
    assert result is None or result is False

    users = UsersService.get_all_users()
    alice_users = [u for u in users if u.username == "alice"]
    assert len(alice_users) == 1


def test_get_all_users():
    UsersService.create_user("X", "Y", "xy", "123", 50)
    users = UsersService.get_all_users()
    assert len(users) >= 2  # admin + xy (and maybe others)


def test_update_user_balance():
    # create a user
    UsersService.create_user("Tom", "Tester", "tom", "tom123", balance=100.0)
    user = UsersService.get_user_by_username("tom")

    # update balance
    UsersService.update_user_balance(user.id, 500.0)

    updated = UsersService.get_user_by_username("tom")
    assert updated.balance == 500.0