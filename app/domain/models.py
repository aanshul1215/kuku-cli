from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class User:
    """
    Represents an application user.

    Required by spec:
    - first_name (str)
    - last_name (str)
    - username (str)
    - password (str)
    - balance (float)
    """
    first_name: str
    last_name: str
    username: str
    password: str
    balance: float
    # Extra flag for admin; allowed even though not in spec
    is_admin: bool = False


@dataclass
class Investment:
    """
    Represents a single investment held in a portfolio.

    Required by spec:
    - ticker (str)
    - quantity (int)
    - purchase_price (float)
    """
    ticker: str
    quantity: int
    purchase_price: float


@dataclass
class Portfolio:
    """
    Represents a user portfolio.

    Required by spec:
    - id (int)
    - name (str)
    - description (str)
    - holdings (list[Investment])
    """
    id: int
    name: str
    description: str
    holdings: List[Investment] = field(default_factory=list)


@dataclass
class Security:
    """
    Represents an available security in the marketplace.

    Required by spec:
    - ticker (str)
    - issuer (str)
    - price (float)
    """
    ticker: str
    issuer: str
    price: float
