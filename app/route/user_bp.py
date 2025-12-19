from flask import Blueprint, request
from app.services.users import UsersService
from app.database import db
from app.domain.orm import User

user_bp = Blueprint("users", __name__, url_prefix="/users")


@user_bp.route("", methods=["GET"])
def get_all_users():
    users = UsersService.get_all_users()
    return [
        {
            "id": u.id,
            "username": u.username,
            "balance": u.balance,
            "is_admin": u.is_admin,
        }
        for u in users
    ], 200


@user_bp.route("/<int:user_id>", methods=["GET"])
def get_user_by_id(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return {"error": "User not found"}, 404

    return {
        "id": user.id,
        "username": user.username,
        "balance": user.balance,
        "is_admin": user.is_admin,
    }, 200


@user_bp.route("", methods=["POST"])
def create_user():
    data = request.get_json()

    user = UsersService.create_user(
        first_name=data.get("first_name"),
        last_name=data.get("last_name"),
        username=data.get("username"),
        password=data.get("password"),
        balance=data.get("balance", 0.0),
        is_admin=data.get("is_admin", False),
    )

    if user is None:
        return {"error": "Username already exists"}, 400

    return {"message": "User created", "user_id": user.id}, 201


@user_bp.route("/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return {"error": "User not found"}, 404

    db.session.delete(user)
    db.session.commit()
    return {"message": "User deleted"}, 200
