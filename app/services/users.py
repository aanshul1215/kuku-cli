# app/services/users.py

from app.database import db
from app.domain.orm import User


class UsersService:

    @staticmethod
    def create_user(
        first_name,
        last_name,
        username,
        password,
        balance=0.0,
        is_admin=False,
    ):
        session = db.session

        existing = session.query(User).filter_by(username=username).first()
        if existing:
            return None

        new_user = User(
            first_name=first_name,
            last_name=last_name,
            username=username,
            password=password,
            balance=balance,
            is_admin=is_admin,
        )

        session.add(new_user)
        session.commit()
        session.refresh(new_user)
        return new_user

    @staticmethod
    def get_user_by_username(username):
        return db.session.query(User).filter_by(username=username).first()

    @staticmethod
    def get_all_users():
        return db.session.query(User).all()

    @staticmethod
    def update_user_balance(user_id, new_balance):
        session = db.session

        user = session.query(User).filter_by(id=user_id).first()
        if not user:
            return None

        user.balance = new_balance
        session.commit()
        session.refresh(user)
        return user
