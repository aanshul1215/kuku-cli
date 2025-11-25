# db.py
from typing import Dict, List, Optional
from app.domain.models import User, Portfolio, Investment, Security

# ---------------------------
# GLOBAL "DATABASE" STATE
# ---------------------------

# Logged-in user reference
logged_in_user: Optional[User] = None

# Users stored by username
users: Dict[str, User] = {}

# Portfolios grouped by username
portfolios: Dict[str, List[Portfolio]] = {}

# Static list of securities
securities: Dict[str, Security] = {}

# Portfolio ID auto-increment counter
next_portfolio_id: int = 1


# ---------------------------
# INITIALIZATION FUNCTIONS
# ---------------------------

def seed_data() -> None:
    """Initialize admin user and static securities list."""
    global users, securities

    if "admin" not in users:
        admin = User(
            first_name="Admin",
            last_name="User",
            username="admin",
            password="adminpass",
            balance=5000.0,
            is_admin=True,
        )
        users[admin.username] = admin

    securities = {
        "AAPL": Security("AAPL", "Apple", 100.0),
        "MSFT": Security("MSFT", "Microsoft", 120.0),
        "GOOG": Security("GOOG", "Alphabet", 150.0),
    }


# ---------------------------
# HELPER FUNCTIONS
# ---------------------------

def get_next_portfolio_id() -> int:
    """Return next available portfolio ID (int), auto-increment."""
    global next_portfolio_id
    pid = next_portfolio_id
    next_portfolio_id += 1
    return pid


def add_user(user: User) -> None:
    """Add a new user, ensure username is unique."""
    if user.username in users:
        raise ValueError("Username already exists.")
    users[user.username] = user


def remove_user(username: str) -> None:
    """Remove user (only allowed if no portfolios exist)."""
    if username not in users:
        raise KeyError("User not found.")
    del users[username]
    portfolios.pop(username, None)   # remove portfolios entry if exists


def get_user(username: str) -> User:
    return users[username]


def get_user_portfolios(username: str) -> List[Portfolio]:
    return portfolios.get(username, [])


def add_portfolio(username: str, portfolio: Portfolio) -> None:
    portfolios.setdefault(username, []).append(portfolio)


def delete_portfolio(username: str, portfolio_id: int) -> None:
    plist = portfolios.get(username, [])
    portfolios[username] = [p for p in plist if p.id != portfolio_id]
