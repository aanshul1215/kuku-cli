from app.services.users import UsersService


def test_create_user_success():
    # We just call it – we don't assume it returns the user
    UsersService.create_user(
        "Bob", "Smith", "bob", "bob123", balance=2000
    )
    # Now fetch from DB and verify
    user = UsersService.get_user_by_username("bob")
    assert user is not None
    assert user.username == "bob"
    assert user.balance == 2000


def test_create_user_duplicate_username():
    UsersService.create_user("Alice", "A", "alice", "pass", 100)

    # Try to create duplicate
    result = UsersService.create_user("Alice2", "B", "alice", "pass2", 200)

    # Service is expected to either return None or False on duplicate
    assert result is None or result is False

    # There should still be only one 'alice' user
    users = UsersService.get_all_users()
    alice_users = [u for u in users if u.username == "alice"]
    assert len(alice_users) == 1


def test_get_all_users():
    UsersService.create_user("X", "Y", "xy", "123", 50)
    users = UsersService.get_all_users()
    # At least admin + xy (and maybe others)
    assert len(users) >= 2