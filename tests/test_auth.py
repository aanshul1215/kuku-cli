from app.services.auth import AuthService
from app.domain.errors import AuthError


def test_login_success():
    user = AuthService.login("admin", "admin123")
    assert user.username == "admin"
    assert user.is_admin is True


def test_login_failure():
    try:
        AuthService.login("wrong", "wrong")
        assert False, "Login with wrong credentials should fail"
    except AuthError:
        assert True